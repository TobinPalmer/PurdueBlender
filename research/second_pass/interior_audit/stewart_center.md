# Stewart Center (stewart_center) interior audit

**Grade: 3/10.** The footprint, the big halls and the south classroom bays are close. The rest of the interior is largely missing or filled with generic content: two whole floors are absent, most stairs, every elevator and most rooms are gone, and bookstacks run through real rooms.

Audit only. Nothing in the model was changed.

## Sources and method

Model: `modular/buildings/stewart_center.blend` on master (1695 meshes, one collection), cut with Blender at z = 2.5 (floor 1), 6.5 (floor 2) and 10.8 (floor 3), then overlaid on the plans.

Plans in `research/second_pass/buildings/stewart_center/references/`:
- `Stewart_Center_floor_plan_2022_01.pdf`: floors 2 and 3, CAD, dated 2022-09-28. Main source for floors 2 and 3.
- `Stewart_Center_floors_1-3.pdf`: schematic event maps.
- `..._undated_01.jpg`, `..._undated_02.jpg`: partial floor 1 CAD (Fowler end and south-east end).

Also used, but **not** in `references/`: `audit/stewart_center/second_pass/sources/pmu_plan_{basement,ground,first}.jpg` (`interior_layout.md` dates them 02/2023). These are the only full plans of floor 1, ground and basement seen for this audit. They should be copied to `references/`.

Accuracy: floor 2 registers closely (same scale in both directions). Floor 3 sits about 1 to 3 m off in places, and the floor 1 image is low resolution, so no claim below depends on a difference that small on those two. Room numbers are given only where legible.

Severity: S1 = missing or invented structure that breaks the floor. S2 = wrong or missing room, circulation or structure. S3 = wrong detail. S4 = minor.

## Whole building

1. **S1. No ground floor.** Plan: a full floor below floor 1 (Disability Resource Center testing, Purdue Testing Center, IDP, Conference Services, Financial Aid, Admissions, Student Organizations, production rooms under the theatre, tunnels). Model: nothing below grade; lowest floor is z = +1.1.
2. **S1. No basement.** Plan: a second full floor below (mechanical and electrical rooms, production support and shops, storage, studios, Envision Center, tunnels). Model: nothing.
3. **S1. Stairs almost entirely missing.** Plan floor 2 alone shows about a dozen stair cores (four around Loeb, several around the library, the south pair, a central one with lifts, the east end, the north-east annex). Model: only the two stairs in the west Loeb lobby, plus theatre rakes and exterior steps. Floors cannot be reached from one another anywhere else.
4. **S1. No elevators.** Plan: passenger pair and freight shaft by the south side of the library, a large freight shaft on the north side, a lift at the central stacks. Model: no shafts, cars or doors.
5. **S2. No restrooms.** Plan: groups of restrooms on every floor (Loeb, library north-west and south-west, east end of the south corridor, NE annex). Model: no fixtures or enclosed restroom rooms; columns or open floor stand where they belong.
6. **S2. Doors.** Most modeled interior openings are bare gaps. Interior door objects were found only around Loeb, HSSE and service entries.

## Floor 1

7. **S1. Bookstacks in the north entrance.** Plan: north vestibule, then a north-south corridor and storage/stack rooms. Model: three long stack runs fill the vestibule and corridor.
8. **S1. NE block offices missing.** Plan: Registrar and Bursar/ID Card suites with many offices and workstations, the north entry rooms, and the central corridor between them and the Theatre. Model: empty.
9. **S2. Level 01 stacks missing.** Plan: two large stack rooms on the west side of the NE block (one with study carrels). Model: empty.
10. **S1. HSSE Library layout is wrong.** Plan: an oval rotunda, angled study alcoves, a collaborative study room, small group rooms, study tables in the east half, only short stack areas at the north and south. Model: six long east-west stack rows cross the east half, through study areas and the small group study rooms.
11. **S2. Library level changes missing.** Plan marks UP/DN steps and short stairs inside the library. Model floor is flat at +1.1.
12. **S2. Rotunda.** Plan: a continuous oval ring. Model: four small angled piers, no ring at wall height, about 1.5 to 2 m west of the plan center.
13. **S2. Library perimeter rooms missing.** Angled north and south study rooms, reception office cells and restrooms on the west side are absent. The NE study area with its angled walls is replaced by a plain rectangular grid of walls.
14. **S2. Shipping/receiving and north service rooms missing,** including the freight elevator.
15. **S1. South corridor, north side, missing.** Plan (`undated_02` and PMU first): storage rooms, Meeting Room 111, lounges 109A/B/C, restrooms 103/104/107, custodial 105, the east stair and storage 101. Model: open floor with freestanding columns, including where the restrooms are.
16. **S2. Fowler Hall lobby and support rooms missing.** Plan (`undated_01`): lobby 1H02 with two stairs, storage 129B/C, ticket booth 130B, office 130A, vestibule, corridor 130D. Model: the hall itself is there; the lobby side is bare.
17. **S3. Welcome Center 102.** Plan: office 102B with four workstations and conference room 102A, both enclosed. Model: desk, seats and partial partitions; the two rooms are not laid out as drawn.
18. **S3. Admissions.** The four huddle rooms along the south are close. The office suite to their east does not match room for room.
19. **S3. West side small rooms** (the strip of booths and offices behind the West Foyer) do not appear in the section.

## Floor 2

20. **S1. Invented library fill.** Plan: open floor on a column grid with perimeter rooms (241 to 248 area, small rooms along the west and south), offices 210, 210A, 219, stairs and lifts. Model: 21 identical stacks and two rows of identical fin carrels laid across the whole area. The stacks pass through real rooms (210/219) and circulation. Note the sheet shades part of this floor "book removal and renovation", so current shelving there is unknown; the wall and room errors stand either way.
21. **S2. Column grid wrong.** Plan spacing is about 6.7 m both ways. Model spacing is about 5.6 m (the figure `interior_layout.md` assumes), so columns land between the real ones. Columns are modeled only in the west half; the plan has them in the east half too.
22. **S1. Central stacks Level 3 missing** (the two rooms labelled "STACK - LEVEL 3").
23. **S1. NE annex offices missing:** the 265 to 269 suite with its inner offices, and the 270s rooms (271A/B/C, 273 to 277). Model: blank.
24. **S1. Stacks invented in an office suite.** The 264 area is a cluster of small offices. Model puts six shelf runs there.
25. **S2. East of the two tall meeting rooms missing.** Plan: two large rooms (labelled 279 west and 278 east on the sheet) with corridor 2H03 between them. Model: only a box for the west one; no east room and no corridor. `interior_layout.md` appears to have the two numbers the other way round; check.
26. **S2. South corridor north side missing:** 201, 203, 203A, 205, 207, 209, 213 and the restrooms. Model: empty.
27. **S2. Loeb balcony level:** the two east side stairs, restrooms and rooms beside the proscenium (280/283 area) are missing. The spiral stair at the stage's north-east corner is missing. The room east of the stage house (286) is not built.
28. **S3. Loeb balcony shape.** Row arcs and the front edge only roughly follow the plan; the side walls splaying to the proscenium are not modeled as drawn.
29. **S3. Room 206** (the south-east bay) has two columns on the plan; none in the model. 226 work room is only partly laid out.

## Floor 3

30. **S1. Library floor is the same copy-paste fill as floor 2** (same stacks, same half-width column grid). Plan: a row of about nine small offices along the north side; model's fins do not match their walls or depth. Shading again marks a renovation area.
31. **S1. NE block completely empty.** Plan: dozens of small study rooms and offices (382/383/384 series), a stair, restrooms, the ramp to stack level 4. Model: outer walls only.
32. **S2. Stacks Level 5 missing.**
33. **S2. South-side rooms north of the corridor wrong.** Plan: restrooms, a stair, lifts, several small offices and a canted conference room, then three larger rooms to the east. Model: evenly spaced partitions that ignore these; only the canted room is recognisable.
34. **S2. South pair of stairs** in the south-west pavilion is drawn on the plan; model has partitions but no stairs.
35. **S3. Loeb upper level.** Plan: a curved gallery over the house and three rooms with a stair at the west. Model: ceiling arcs only, placed further east, and the west rooms are divided differently.
36. **S4. South classroom with rounded corners** (second from the east) is modeled square.

## What is roughly right

- Outer footprint on floor 2.
- The south bay classrooms on floor 2 (214A to D, 218A to D, 202, 204, 206 walls) and the five large south rooms on floor 3.
- Loeb house, stage house and balcony position; Fowler Hall shell and stage end; the floor 1 Theatre position; the south lobby's four columns; the West Foyer double height.

## Not verifiable

- Furniture, finishes, ceilings and lighting (plans do not show them reliably).
- Fourth floor/attic (Room 462): no plan seen.
- Seat counts and rake for Loeb and Fowler. `interior_layout.md` says the rakes were deliberately compressed to stay above z = 0, which conflicts with the plans showing both halls dropping into the ground floor.
- Current layout of areas shaded for renovation on the 2022 sheet.

## Suggested rebuild order

1. Stairs, elevators and restroom cores on all floors.
2. Remove generic stacks and carrels; lay out floors 1 to 3 from the plans on the 6.7 m grid.
3. NE block and south corridor rooms.
4. Ground floor, then basement.
