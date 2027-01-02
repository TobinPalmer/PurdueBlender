# Hovde Hall (HOVD, `hovde_hall`): interior audit

**Grade: F interior. A- footprint.** The shell and portico match the plans well. The inside was invented before any plan was available (the repo's `interior_layout.md` says so) and it is wrong in its layout, stairs, elevator and named rooms.

## What was compared
- Drive sheets hovd-b, hovd-gr, hovd-1 to hovd-4 (Purdue Maps & Records, 2017; staged, not committed). Ground is the 000s sheet, floors 1 to 3 the 100s to 300s, 4 is the attic. The repo has no `references/` plans for this building.
- Model: `hovde_hall.blend` from master, cuts about 1.6 m above each floor, object list, repo renders 06 to 11, `interior_layout.md`.
- Limits: room counts are approximate, read by eye. u is the long axis (higher toward NW), front = portico side.

## What is right
- Outline, end pavilions, six-column portico and front steps. Proportions match closely.
- Four occupied levels (G, 1, 2, 3) under an attic.
- One secondary stair in the SE rear wing sits where plan stair S01 is.
- Central entrance lobby on floor 1.

## Critical
1. **Main stairs are wrong.** Plans: two straight open stairs (S02, S03) on either side of the central hall, running parallel to the long axis, G through 3. Model: one imperial stair in a double-height hall in the rear projection, F1 to F2. Neither plan stair exists in the model.
2. **A second secondary stair is invented.** Plans show one (S01, SE side). The model mirrors it into the NW wing.
3. **Elevator is in the wrong place.** Plans: E01 at the front, just SE of the entrance, all floors. Model: SE rear pavilion.
4. **The same mirrored corridor layout is stamped on every floor.** Plans differ strongly by floor, with a wide central hall between the two stairs and back corridors behind them on 2 and 3, and suites with internal halls. The model has one straight corridor with a row of large rooms each side.
5. **About half or fewer of the rooms.** Plan vs model, roughly: G 40 vs 22, 1: 45 vs 18, 2: 50 vs 18, 3: 55 vs 22.
6. **No basement.** Plan hovd-b shows a full level (B0xx rooms and tunnel connections). The model stops at grade; the repo doc says this was a choice made for rendering.

## Floor by floor
**Ground**
- Major: the large central rear room 045 is missing, and the middle of the model has dividing walls across where hall GH01 runs straight through.
- Major: suite 005 (with 005C/D/E), suite 055 (055A-C), suite 065 (065A-D) and suite 060 are missing.
- Major: restrooms 001 and 069 beside the front lift entrance, and the ramp at the SE rear, are not there.

**Floor 1**
- Major: SE suite 113 (113A-C) and the office cluster 105-112A are replaced by a few large rooms.
- Major: NW open suite 147/138 with offices 131-144 is missing.
- Major: restrooms 126/127 beside the rear exit are not there.
- Minor: the passage to the Music Hall (1H05) has no interior (the repo doc excludes the connector).

**Floor 2**
- Critical: the "President's office" is a large suite invented directly behind the portico. The plan has ordinary rooms there (247A, 247, 246) and the elevator.
- Critical: the Trustees' Room is placed in the NW front wing, where the plan has separate rooms 240, 241, 242. The repo doc itself ties the Board to HOVD 247, which is a smallish room near the center front.
- Major: the room 200 reception with its counter belongs in the middle band SE of the central hall. The model puts the reception furnishing in the front row.
- Major: rooms 206 and 210 (large SE end rooms), suites 231 and 232, and room 231G are missing.
- Major: restrooms 219/221 (rear center) and 208 are missing.

**Floor 3**
- Major: the open office 330 with its cubicle grid is absent.
- Major: offices 343-353B, suite 301-312 and the rear row 313-335 do not match.
- Major: restrooms 325A/327A (rear center) are missing.

**Attic**
- Minor: nothing modelled inside. Plan hovd-4 shows structure and one room (401).

## Restrooms
The builder script puts restrooms in the SE rear wing. No plan floor has its main restrooms there.

## Renders and docs
Renders 06 to 11 are polished but show rooms and a stair the plans don't support (07 stair hall, 08 President's office, 09 Trustees' Room). The Trustees' and President's room finishes come from period photographs and may be fine as finishes; their placement is not. `interior_layout.md` still says no floor plan was found, which is out of date.

## Fix order (not done, grading only)
1. Replace the imperial stair with S02/S03, drop the NW secondary stair.
2. Move the elevator and restrooms.
3. Lay out G to 3 from their own sheets.
4. Re-place the President's and Trustees' rooms.
5. Add the basement.

## Follow-up, January 1, 2027

Interior rebuilt from the six floor sheets (`modular/buildings/build_hovde_hall_plan_interior.py`). The grade above is for the old interior and has not been re-scored.

- Basement and floors G to 3: walls traced from the sheets' vector linework; stairs S01, S02, S03, BS02 and lift E01 at plan positions, with slab openings.
- Invented imperial stair, second secondary stair and period-room fittings removed. Exterior meshes are unchanged.
- Estimates: basement depth (3.6 m), wall heights, stair directions for S02/S03, desks and restroom fixtures. Door leaves, the Music Hall passage, basement tunnel rooms south of the footprint and the attic room are not modelled.
- Room-number labels are not re-added yet.
