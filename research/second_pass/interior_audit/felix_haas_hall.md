# Felix Haas Hall (HAAS): interior audit

**Plan fidelity: 2.2/10.** The outline, including the east entry annex, is recognisable. The interior is not Haas Hall. All three floors repeat one template: a single straight corridor with large identical classrooms on both sides. The real building has ring corridors around a central core and dozens of small offices, labs and service rooms that differ by floor.

- Reviewed: 2027-01-01
- Asset: `modular/buildings/felix_haas_hall.blend`
- SHA-256: `039fbfa8b08a99b88364007b684fede52e3cb3ad6d0ebebd08c46635a783dab3`
- Method: read-only. Mesh cuts at z = 1.6, 5.5 and 9.3 m and top views cut at 2.6, 6.4 and 10.0 m. Geometry not changed.
- Orientation: plan north = model +y; the annex is on the east.

## Evidence
- **A. Current, official.** Purdue emergency plan, revision 04/09/26: three floors (ground, 1, 2), entrances on the south, west and east, and the room uses per floor: https://www.purdue.edu/operations/emergency-preparedness/haas/
- **B. Computer Science department room diagrams**, ground, first and second floor, PDFs dated 2016-08-16: https://www.cs.purdue.edu/resources/docs/HAAS_ground.pdf , https://www.cs.purdue.edu/resources/docs/HAAS_first.pdf , HAAS_second.pdf in the same folder.
- **B. Floor sheets dated October 2017**, floors 1 to 3, unlicensed third-party copies of Purdue drawings.
- A search found no renovation after these drawings. That is not proof there was none.

## Discrepancies

| Severity | Where | Plan shows | Saved model has |
|---|---|---|---|
| Critical | All floors, layout | Loop corridors around a central room core; layout differs on each floor | One straight corridor, five large rooms on each side, copied on all three floors |
| Critical | All floors, rooms | Dozens of offices, labs and conference rooms (floor 1 alone has rooms 101 to 176) | About ten generic classroom bays per floor, one of them a lounge |
| Critical | Stairs | Separate enclosed stairs: at the annex link (S01), northwest (S02), south (S03), plus a short stair S04 | One open stair standing inside the corridor near the north end, plus the entry stair in the annex. No south stair |
| Critical | Elevator | Lift 1E01 in the northwest corner | None visible |
| Critical | Restrooms | Men's and women's on the ground floor (G013, G041) and floor 1 (117, 119) | None |
| Major | South entrance | Listed in the emergency plan, at the south stair | South wall at ground level is all windows |
| Major | Floor 2 large rooms | Large labs and rooms such as 234, 257, 266, 274 | Same small-classroom template as the floors below |
| Major | East annex, floors 1 and 2 | Floor 1: 101, 101A, 102, 104, 106 around lobby 1H01. Floor 2: suite 202 with 202A to 202F | Open lobby and lounge, no offices |
| Moderate | Top level | A third-level sheet shows partitions, 3U01 and stair 3S04. The emergency plan counts only three floors, so this is likely attic or service space | Not modelled |

## What matches
- Building outline with the projecting east annex.
- Three occupied floors.
- East entry steps and lobby, and a west entrance.

## Lead for the fix sweep
The file holds a hidden, non-rendering collection, `HAAS_PreRebuild_SchematicInterior_Archive` (589 objects), with room partitions, three named stairs, a lift core and restroom fixtures. It looks like an earlier plan-based interior that the generic fit-out replaced. I did not check its accuracy. Check it before rebuilding from scratch.

## Limits
- Undimensioned drawings; room-by-room positions were not measured.
- Finishes and furniture were not graded.
- Floor 2 evidence rests on the 2017 sheet.
