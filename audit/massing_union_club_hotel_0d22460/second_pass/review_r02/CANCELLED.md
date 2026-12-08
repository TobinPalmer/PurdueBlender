# review_r02: cancelled before scoring (no result)

- Reviewer conversation 29ff83e5-18bb-49b8-bd57-56dc6d623bc1 was started at 2026-12-08 01:17Z on r02
  (sha eb2f11307edb67b0ba97b2124ea9833edba84fb792a6855ca4c71339e5052ce2).
- The modeler stopped it at about 01:22Z, before it had rendered or scored anything (only empty folders
  and its cache copy existed). The reason is a build defect in r02 that the modeler found after the
  launch:
  - `UCH_CantedBay_Walls` has 0 vertices (r02/inspect_copy.json): the canted bay has no wall mesh.
  - The empty object sits at the origin, so the collection bounds grow to x 0-277.9, y -284.9-0
    (r02/fresh_open_check.json). sp_render frames the 13 standard views on those bounds, so the
    building is tiny in every r02 standard view and missing from eye_north.
  - Cause, shown by `tools/canted_probe.py` (express lane, 2026-12-08 01:20Z, result in
    r02/canted_probe.txt): the recessed-frieze cutters run the full length of each canted-bay edge,
    overlap at the corners, and the EXACT boolean then returns an empty mesh.
- No score exists for r02. The fix goes into r03, which gets a fresh primary review.
