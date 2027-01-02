> Caveat: graded against third-party Drive sheets only (older scans, no repo blueprints). Some rooms may have changed since.

# Mann Hall (MANN), interior audit

**Grade: D-.** The rotunda is in the right place and the outline is close. Almost everything inside it is invented or misplaced, although finishes are heavily detailed.

Compared: model massing_mann_hall_2b4ebda (cuts at F1 and F2, object extents) against Purdue Maps & Records sheets mann-b, mann-1, mann-2 (plot date 9/18/2017). The repo has no reference plans for Mann. Positions are by eye at about 20 px per metre, so treat distances as roughly +/- 2 m. No confidential or restricted marking seen on the rendered sheets.

## Right
- Rotunda centre and approximate radius at the north end.
- F1 outline and the F2 setbacks at north and south.

## Critical
1. **Restrooms in the wrong part of the building.** Sheets put 124/128 (F1) and 224/228 (F2) in the west service strip against the west wall. Model has two stacked stall cores mid-building (about x -767..-760, y -497..-489), roughly 8-10 m too far east.
2. **Elevator not at the rotunda centre.** 1E01/2E01 is a freestanding shaft in the middle of the rotunda with a screen wall beside it. Model has no shaft there; elevator items sit on a flat wall near x -760.
3. **Main stair wrong.** 1S01/2S01 is a broad curved stair sweeping around the rotunda's north-west side (about x -769, y -467). Model has a straight stair along the NW curtain wall (x -778..-773).
4. **Enclosed stairs 1S02 and 1S03/2S03 not built as stair rooms** in the west strip.
5. **F1 room layout essentially absent.** Sheet 1 has about 45 rooms: 101/101A, the 105 suite with 105A-N, 112, 113, 116, 118, 153/153A, 154/154A-C, 160/160A-E, 166/166A-E, 120, 132, 136, 148, vestibules 1H03/1H04. Model has about a dozen large bays with arbitrary notches.
6. **F2 room layout absent.** 225 with 225A-J, 266 with 266A-E, 261, 243/A/B, 201, 203, 216, 220, 232, 236: none of the perimeter offices exist. One long spine wall and three cross walls stand in.
7. **Basement missing.** Sheet b shows a large high lab B017, B016, suites B041, B066, B067 and service rooms. The dossier excludes it under a Z >= 0 rule.

## Major
- Main corridor: sheets run 1H01/2H01 along the west service strip. Model's long wall runs near x -760, east of centre.
- Room identities in interior_layout.md contradict the sheets: "MANN 160" is described as the curved cherry conference pod, but 160 is a south-end suite with offices 160A-E (the curved room beside the rotunda is 112). 153/154/166 are all called east research wings; 154 is an interior room with 154A-C.
- F2 "South-West Clerestory Research Studio" (Zone 8) does not exist: that area is kitchen 216, 220, restrooms, 232/236, corridor 2H01 and 261.
- The F1 south "seminar and break commons" pavilion takes the place of 148, the 160A-D office row and part of 166/160.

## Minor
- F1 rotunda ring is only a half arc plus a U-shaped enclosure; curved room 112 and the door set to suite 105 are not formed.
- Canopy posts and vestibule 1H02 at the north entry not checked in detail.

## Fix order
1. Move restrooms and stairs into the west strip; put the elevator in the rotunda.
2. Rebuild the curved stair.
3. Retrace F1 and F2 partitions from the sheets, then correct the dossier's room identities.
4. Decide on the basement.
