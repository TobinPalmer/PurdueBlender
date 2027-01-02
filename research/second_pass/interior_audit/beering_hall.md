# Beering Hall (BRNG, `beering_hall`): interior audit

**Grade: F interior. B for footprint and massing.** The outline, stair positions and setbacks are mostly believable. The rooms inside are a repeated generic template that matches no floor of the plans.

## What was compared
- Repo: `research/second_pass/buildings/beering_hall/references/beering_hall_floor_plans_B_1_3_6_2022.pdf` (BOT exhibit, 2022-09-28: B, 1, 3, 6).
- Drive sheets brng-b and brng-1 to brng-8 (staged, not committed). brng-3 is an older scanned, hand-annotated sheet; the 2022 exhibit was used alongside it.
- Model: `beering_hall.blend` from master, horizontal cuts about 1.6 m above each floor slab (F1 to F7), object list, and repo renders 05, 06, 07, 08.
- Limits: room counts are approximate, read by eye. F4 to F6 were compared as a group, not room by room. Furniture was only checked in the four renders. Dimensions are model units from the cuts; the plans were not scaled precisely.

## What is right
- F1 outline: west bar, east wing with rounded end, and semicircle, in about the right proportions.
- Four stairs sit where the plans put them (core, north, south, far northeast).
- F4 and up shrink to the east-west tower with low roofs over the west bar.
- A round room exists at the southeast end of F7 (7150).
- F2 has an auditorium in the semicircle (2280).

## Critical
1. **No basement.** Plans show a full occupied floor (B202 to B298: classrooms including the curved B280/282/286, the large B298 under the east wing, restrooms, elevators BE01-04, stairs BS01-04). The model starts at ground level.
2. **West bar has the wrong circulation on F1 to F3.** Plans: two north-south corridors with a middle band of rooms and restrooms between them. Model: one corridor, a row of 8 large rooms west of it and a shallow band east.
3. **F2 west bar is a copy of F1.** Plan F2 is about 45 small offices (2221-2268) in two rows plus interior classrooms 2273/2275/2291. Model: the same 8 large rooms as F1.
4. **F3 is a template.** Plan F3 is a dense full plate (3100s and 3200s, including suites, large 3276 and 3287). Model repeats the F1/F2 layout with a few large rooms south of the wing.
5. **F7 is mostly empty.** Plan: about 22 offices on a central corridor (7124-7146), restrooms 7112/7113 and suite 7105 at the west end. Model: 3 very large rooms in the wing.
6. **East wing office counts are far short on every floor.** Plans: north row, corridor, double row of small offices, corridor, south row (about 40 to 55 rooms). Model: about 11 north, 4 large central rooms, about 7 south.

## Floor by floor
**F1**
- Major: tiered room 1245 is missing.
- Major: middle-band rooms missing or merged (1243, 1255, the 1289 suite, 1269/1271/1273).
- Major: semicircle suite 1290A-V (inner rooms and inner curved corridor) is replaced by an open lounge with tables ringed by small offices (render 07).
- Major: south suite 1274A-F and north rooms 1212-1216 do not match in count or shape.
- Minor: west-side classrooms are 8, plan has 9 (1222-1268).

**F2**
- Major: tiered hall 2290, north of the large auditorium, is absent.
- Major: 2280 faces the wrong way. The plan's stage is on a diagonal at the northwest with rows fanning southeast. The model's stage is flat against the west side.
- Major: 2280 has visibly fewer seat rows than the plan (model rows A-G, about 130 seats).
- Major: suites 2216A-J and 2274A-H are not modelled as such.

**F3**
- Major: see Critical 2 and 4. The suite at the west end (3216A-H) and the small-office clusters (3113, 3119A-E) are missing.

**F4 to F6**
- Major: same stamped layout on all three. Plan suites (4115, 4121, 4108A-E and their counterparts) are missing.
- Major: no restroom stalls visible at the tower's west end, where the plan shows restrooms (4187/4188 on F4).

**F7**
- Major: the plan's narrow bar has roof setbacks on both long sides. The model sets back only the south side.

**Penthouse**
- Minor: 8101, elevator room 8101A and stair 8S01 have no interior.

**All floors**
- Major: plans show four elevators (two each side of a lobby). The cuts show only two plain rectangular enclosures, with no cabs or doors I could identify.
- Minor: no room numbers or per-room object names. Interiors are merged into the floor objects, so nothing can be checked or edited by room.

## Renders
05 (lobby), 06 (auditorium), 07 (semicircle commons) look finished, which hides the problem: 07 shows a space the plan does not have, and 06 shows the room turned the wrong way. The lobby desk and signage can't be checked from plans.

## Fix order (not done, grading only)
1. Rebuild the west bar's two-corridor layout on B to F3.
2. Add the basement.
3. Lay out each floor from its own sheet, starting with F2 offices and F7.
4. Redo 2280's orientation and add 2290 and 1245.
5. Replace the F1 semicircle with the 1290 suite.
6. Four elevators, upper-floor restrooms.
