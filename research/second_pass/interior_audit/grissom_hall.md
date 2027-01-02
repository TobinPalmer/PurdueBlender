# Grissom Hall (GRIS): interior plan audit

**Plan fidelity: 3.5/10 (fail).** The main exterior walls, window rhythm and end stair towers line up well with the plans. The office grids, restrooms, interior stairs, elevator location, roof-level massing and basement do not. This rates agreement with the plans, not the project's strict grade. No model edits were made.

Reviewed January 1, 2027. Asset: `modular/buildings/grissom_hall_01fd0e0.blend`, Git LFS SHA-256 `d49b6aba1f988fc74bcfdffa96c9b0eb7e6a7ec18fa470db94919db32cacf57c`, opened read-only. Horizontal mesh sections were cut at several heights and overlaid on the plans (1.6, 6.6 and 12.1 m for floors 1 to 3). Blender 5.0.1 warned that the file was saved by a newer version; this was not a newer-version or merged-scene check.

## Evidence and scope

- **A:** Purdue University Maps & Records floor sheets, basement and floors 1 to 4, footer printed 4/2/2018 (after the 2014-15 renovation). These are unlicensed third-party rehosts used for reading only. Not in the repo, and no sheet images are attached.
- **B:** [Purdue Building Emergency Plan](https://www.purdue.edu/operations/emergency-preparedness/gris/), revised 05/08/2026: three above-ground floors and one basement, room 103, basement room B047 reached by the center stair.
- **C:** [2026 Purdue event layout](https://www.purdue.edu/undergrad-research/conferences/summer/GrissomHallMap.pdf): first-floor adjacencies (103 and 133 opposite 102, 118, 126, 134). Not to scale.
- **D:** [Tradeline account of the renovation](https://www.tradelineinc.com/reports/2016-3/developing-five-year-strategic-plan-accelerated-growth): seven classrooms on floor 1, perimeter workstations, interior offices, moved elevator.

Scored: basement and floors 1 to 3. The level 4 sheet reads as roof and mechanical space and is not scored. The repo file `audit/grissom_hall_01fd0e0/sources/purdue_renovation_levels_2015.pdf` is a 2021 Schleman Hall and Stewart Center budget packet, not Grissom drawings. The Fall 2010 evacuation sheets predate the renovation and were not scored.

Critical = whole occupied level or major destination missing or badly wrong. Major = meaningful layout or circulation mismatch. Moderate = local simplification.

## Discrepancies

| Severity | Where | Plan shows | Saved model has |
|---|---|---|---|
| Critical | Basement (A, B) | Occupied basement with B047 shelter room, support rooms, stairs and elevator stop. | Nothing below grade (lowest mesh -0.07 m). Check the project's below-grade render rule before fixing. |
| Critical | Room 157 wing roof and the strip north of the west wing (A) | Floor 2 sheet draws both as roof, outside the occupied floor. | Enclosed, windowed upper floor over the 157 wing on floor 2, and the west wing pushed about 3.5 m north on floors 2 and 3. |
| Critical | Floor 2 offices (A, D) | Two rows of enclosed interior offices (260-294), a four-office cluster (231-237), rooms 241-247. | Almost none enclosed. Open fins and panels on the east side, three cross walls through open room 265. |
| Critical | Floor 3 offices (A, D) | Same module pattern (360-394, 331-347). | Two long north-south walls run down the middle of both office columns. Cross walls cut open areas 365 and 383. Rooms do not match. |
| Major | Restrooms, floors 1-3 (A) | Restrooms at 150/151, 250/252, 350/352 near the elevator. | Fixtures are stacked in the west wing: inside lecture room 103 on floor 1 and around rooms 209-217 / 301-316 above. No restroom enclosures at the plan locations. |
| Major | Elevator (A, D) | Elevator 1E01/2E01/3E01 beside room 249 and the student center. | Nothing there. The only shaft-like box is about 12 m south, near 249A/325. |
| Major | Interior stairs (A, B) | Stairs 1S04 and 3S05, the stair by room 157, and the center stair to B047. | Only the two end-tower stairs were found. |
| Major | Lecture room 103 (A, C) | One clear tiered room. | Partition walls run through it. Seating tiers were not assessed. |
| Major | Floor 1 office wing, 163-191 (A) | About 18 small offices. | Essentially no office enclosures. Two walls cross the open student center (160) just south of them. |
| Major | Room 157 suite (A) | Enclosed suite, 157B-E. | Exterior walls only. |
| Major | Floor 2 and 3 west wing rooms (A) | Floor 2: 209A-C, 213-217. Floor 3: 301-318. | A coarse cross of partitions; most small rooms are missing. |
| Moderate | Floor 1 classrooms (A, C) | 102, 118, 126, 133, 134, 125. | 118 is about 2.5 m too narrow, the 133/134 wall is about 3 m north, and an extra wall crosses 125. |

## What matches

Main exterior walls and window rhythm on floor 1, both end stair towers, the main west-wing corridor wall, and the 232/334 side of the 224/324 rooms.

## Limits

No current survey or as-built dimensions. The 2018 sheets may miss later changes. Distances are approximate, read from a hand-registered overlay. Doors, furniture counts, code and accessibility were not graded.
