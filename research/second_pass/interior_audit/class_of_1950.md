# Class of 1950 Lecture Hall (CL50): interior audit

**Plan fidelity: 4.2/10.** The lecture hall, its front wall and chalkboard, the rear booth, the three classrooms in the curved south bay and a pair of open stairs are recognisable. Most of the rest of the plan is not there: the restrooms are missing or on the wrong side, an enclosed stair and four entry vestibules are absent, the side rooms are invented, and the hall seats 357 instead of 470.

- Reviewed: 2027-01-01
- Asset: `modular/buildings/class_of_1950.blend`
- SHA-256: `3ebbaf54772e80506142b915a197e355a383a5bd3719c58a228305cc61719eef`
- Method: read-only. Mesh cuts at z = 1.6, 2.8, 5.5 and 7.5 m, mesh-island counts, and top views cut at 3.4 and 8.5 m. Geometry not changed.
- Orientation: plan north = model +y, plan east = model +x.

## Evidence
- **A. Current, official.** Purdue emergency plan for CL50, revision 04/13/2026, with its first-floor drawing and four exits (two south, one north, one west): https://www.purdue.edu/operations/emergency-preparedness/cl50/
- **A. Room data.** Registrar lists CL50 224 at 470 stations, 248 for exams: https://www.purdue.edu/registrar/location/west-lafayette/page/5/ . Seat-by-seat chart (rows A to O, four blocks), a copy on a Purdue faculty page: https://engineering.purdue.edu/~smidkiff/ece30862/tests/CL50-224.pdf
- **B. Floor plans, floors 1 to 3.** Unlicensed third-party copies of Purdue drawings, file date May 2008, used for reading only and not published. Floor 1 matches the drawing in the 2026 emergency plan. Floors 2 and 3 have no equally current check.

## Discrepancies

| Severity | Where | Plan shows | Saved model has |
|---|---|---|---|
| Critical | Floor 2 restrooms | 232 on the east side and 216/216A on the west side | No restrooms. Lounge chairs and study tables stand there |
| Critical | Floor 1 restrooms | 104 and 106 near the northwest corner | Two restroom compartments on the east side |
| Critical | North stair | Enclosed stair 1S01 / 2S01 / 3S01 in the middle of the north side | No stair. Open strip behind the hall wall |
| Critical | Lecture hall capacity and layout | 470 seats, 15 rows (A to O), four blocks with a centre aisle | 357 seats (714 seat parts, two per seat), 14 rows, three blocks, no centre aisle |
| Major | Entries | Double-door vestibules 1H01 (west), 1H05 (north), 1H03 and 1H04 (south corners, projecting) | No vestibules, only glazing in the outer walls |
| Major | Hall shape and size | Long hall, angled sides, rounded back on floor 1 with corridor 1H02 wrapping it | Plain trapezoid with a flat back, about 19 m deep. Noticeably shorter than the plan (roughly 20%, judged from proportions) |
| Major | Floor 1 side rooms | 102, 113, 115 on the west; 108 at the northwest; east side is mostly corridor | A near-mirrored set of rooms on both sides, furnished with tables |
| Major | Mechanical room 1U01 | Large room in the northeast corner | Absent |
| Moderate | Open stairs | East and west walls, about mid-building | Present as two-flight stairs, but roughly 5 to 7 m too far south |
| Moderate | Floor 1 south corridor | Clear corridor between hall and rooms 121 to 129 | Five round columns in a curve that the plan does not show there |
| Moderate | Floor 2 concourse | Open concourse 2H01, restrooms at both sides | Tables and chairs in place of the restroom blocks (furniture itself is not provable from plans) |

## What matches
- Curved south facade with its round columns.
- Three rooms in the curved bay (121, 125, 129).
- Hall position in the middle of the building, tiered from floor 1 up to floor 2, chalkboard at the north end, booth 224A at the south.
- Two-flight open stairs on the east and west sides, with openings in the floor above.
- Third floor is essentially roof.

## Limits
- Positions and sizes are read from undimensioned drawings, so distances are approximate.
- Finishes, furniture and door swings were not graded.
- Seat count assumes the model's paired seat parts are seat and back, which their layout supports.
- Floor 3 was checked only for major content; the model has no 3S01 stair.
