# Interior audit: Wetherill Laboratory of Chemistry (WTHR)

**Grade: C.** Best interior audited by this grader so far: shell, light courts, corridor ring, WTHR 200 hall, tiered rooms and most stairs are broadly right. Room subdivision is badly flattened on floors 1 to 4, and the basement is missing.

## Compared
- Model: WTHR2_* objects in the master scene, cut at z = 0.8, 4.1, 8.1, 12.1, 15.8 m.
- Plans: repo `references/WTHR_first_floor_plan_2024.pdf` (floor 1 only, current) and Drive sheets wthr-b, 1 to 5 (older scanned, hand-annotated; undated by this audit). Restricted-marking text search found nothing (scans, so this is a weak check). Nothing from Drive committed.
- Not checked: existing renders, door-by-door swings, heights/sections, exterior. Room counts are by eye. wthr-b was only seen at thumbnail size.

## What is right
- Footprint, wings, both light courts and the corridor ring line up.
- Room 104, 160 and 172 have seating in the right places.
- WTHR 200 sits in the right volume at the centre.
- Stairs S02 to S07 and the south entrance stair have counterparts.

## Critical
1. **Basement not modelled** (nothing below z = -0.6). wthr-b shows a full, dense floor (B10s to B90s, B81xx suite, unexcavated areas). The repo interior_layout.md also describes its labs and shops.

## Major, by floor
**Floor 1**
- North-west 140 to 159 suite: plan has about 15 rooms (143 to 159, 145A to 150); model has about 4 large bays.
- North centre: plan has 141, 141B, 142, 140 and room A along the corridor plus 141A and 127 behind; model is essentially one open bay.
- North-east 116 suite: plan has about a dozen small offices in two columns (116A to L) off an internal passage; model has a single column of about 5 rooms.
- South-east 107A to E plus 110A/B: plan has a row of about 7 small rooms; model has about 3 large ones.
- Elevators E02 (by the north-east corridor junction) and E03 (north-east, by room B) not visible in the cut. E01 appears present. Verify against object list: no elevator-named object exists in the WTHR2 set.

**Floor 2**
- North range 250A to C, 255, the 265A to H suite, 242A/B, 216/217 inner rooms A to G, 221A to E and the 273/275/277 subrooms are plain open bays in the model.
- Toilet rooms drawn on the plans are not modelled as rooms with fixtures.
- WTHR 200: the floor-2 cut shows an empty shell. Seat rows show only in the floor-1 cut. Check the rake and balcony levels against the sheet before fixing; this may be a cut-height effect, not a defect.

**Floor 3**
- The 331, 333A to F, 345A to F, 353, 355, 357A suites (dozens of small rooms) are flattened into large bays. 327A to F, 373A and 377A likewise.
- 301 library and 301D stacks are present.

**Floor 4**
- Courts and ranges match, but partitions are generic equal bays. The 401A to C, 415A to 430, 450B/440B, 454, 465/465A, 475 and 480 to 482 layouts are not followed.

## Minor
- Floor 1 entrance stair: plan draws a curved central stair (1S01); model has two straight side flights. The 2024 sheet does not settle the shape.
- Floor 1 rooms 120/121 and 165/165A/168 differ slightly in partition positions.
- Floor 5 attic (501 to 505 offices, mechanical space, penthouses) broadly matches; 527, 560 to 565 and 598A to D detail not confirmed.
- Link toward Brown (31xx) is a stub; it is outside this asset.

## Fix order
1. Basement. 2. Floors 1 and 3 suite subdivision. 3. Floors 2 and 4 partitions. 4. Elevators E02/E03 and toilet rooms. 5. Verify WTHR 200 rake/balcony and the entrance stair.
