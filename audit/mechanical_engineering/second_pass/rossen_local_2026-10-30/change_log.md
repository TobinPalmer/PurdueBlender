# Mechanical Engineering — second-pass change log

## r5 (2026-10-30)

Asset SHA-256: `3fdad4c3601eab430733d55ea3ebc51fa8489476b719a12ef92b41ed1eca5ef3`. The user directed that the detached block SW of the 1929 wing be modelled as part of ME (it was left out in r3).

- **Detached block** (new object `ME_SP_Detached_Block_RAIL`):
  - **Footprint:** the official GIS rectangle FID 107, uv(4.81–20.67, 59.06–67.35), on the 1932 axis. The LiDAR parapet edges agree within about 0.5 m.
  - **Heights:** the flat roof is at 9.15 m and the parapet with stone coping at 9.65 m, against LiDAR medians of 9.14 m and 9.6–9.7 m. There is a projecting stone cornice at 8.0–8.25 m, where LiDAR shows returns of about 8.2 m outside the long walls. No rooftop equipment shows in the LiDAR, and none is modelled.
  - **Walls:** old red-brown brick over a limestone base (0–0.9 m) with a stone belt at 4.4–4.6 m.
  - **Entrance:** centred on the SE face, following the 2025 Exponent photo. It is a 3.8 m dark-framed glass storefront with a transom, between brick piers on limestone bases with limestone cap blocks, under a limestone lintel. The centred position comes from the Esri aerial and is approximate.
  - **Windows:** two storeys of rectangular windows, 4 bays on the long faces and 2 on the short faces. These are **estimated**; no elevation photos of the other faces were found.
- **Ownership note:** the separate `american_railway_building` asset (rank 22, unassigned) represents the same building in the campus master. Once r5 is integrated, the master would show it twice unless the coordinator hides or retires that asset.
- Roof stats inside FID857 are unchanged from r4 (0.52 m MAE). The new block lies outside that mask, so its comparison is the table above.

## r4 (2026-10-30)

Asset SHA-256: `caba5cd3d46bdc1e127aa54a0b223e461f52d917fb83c15c1e9b3b134ef78779`. This revision follows the user's review of r3 against an aerial image. Only the west-wing roof well changed.

- **West-wing light well.** The well is now a pentagon instead of a small inset copy of the wing outline.
  - The equal 5.5 m hip bands on the west and south sides are kept, and still rise from the 15.8 m eave to a 19.2 m rim.
  - The east and north hip bands are removed. The sunken flat (17.8 m) runs east to the courtyard block's wall and north to a 0.3 m rim on the north wall.
  - The north-west corner is cut at 45° (parallel to the 1932 bar), where the mall wing's roof meets it. The legs are 3.2 m and about 3.5 m.
  - The 2018 LiDAR flat agrees: it reaches the courtyard wall and the north edge, and it has the same 45° corner cut.
- **Mall-wing roof faces** that rose above the well floor inside the well are cut away by the new `subtract_prism` helper. The mall wing's own geometry is otherwise unchanged.
- Roof error against the LiDAR fell from 0.53 m to 0.52 m MAE. The within-1 m share rose from 91.3 % to 91.5 %.

## r3 (2026-10-30)

Asset SHA-256: `baf4e77d6c75cdc6b7eeaf2ba9d2715d5423b85540838ab925f2b341c8c87a91`. These changes follow the user's review of r2 in Blender.

- **West wing.** The west wall is the GIS north-south face (x −54.2). The north and south walls stay on the courtyard block's lines, so the wing is a trapezoid. Its equal 5.5 m hip ring and sunken flat follow that outline.
- **Side entrance.** A single-storey glazed vestibule now fills the inside corner under the third stair tread of the east service block. It is 4.5 × 3.2 m, with a 4.35 m roof and 4.6 m coping, matching the LiDAR 4.4–5.0 m box at x 2..8, y −25.5..−22.
- **Loading dock.** It sits on the 1929 SW face at u 22.7–26.8, v 54.9–63.1 (LiDAR 3.6–4.1 m, 4.1 × 8.2 m on the 1932 axis). It has a concrete platform, a flat steel canopy on two posts, bumpers, and a 3.2 m overhead door. The 1929 ground-row windows behind the dock were removed.
- **Not modelled: the detached block south of the east service block.** The user flagged it as part of ME. The official Purdue GIS snapshot identifies it as FID 107, the American Railway Building (RAIL), 2 levels. The research dossier and queue (rank 22) treat it as a separate, unassigned asset (`american_railway_building`). LiDAR puts its roof at 9.1–9.2 m with a 9.6 m parapet, which supports 2–3 storeys, not 4. It is left to that asset per the ownership rules in `modular/AGENTS.md`.

## r2 (2026-10-30)

Asset SHA-256: `9ec68a182b326fa15f84abca92a8f523e912c6fe1a6f163245981efe2fa3b2c6`.

The user reviewed the plan directly in Blender and gave these directions. They override the LiDAR-derived skew used in r1.

- **Plan regularised.** The Gatewood west wing and courtyard block are rectangles at exactly 45° to the 1932 bar, sharing their north and south wall lines. Every other wall is at 0° or 90° to the bar.
- **Equal roof widths.** Every hip roof has equal slope bands on all sides, with 45° hips: 1932 6.0 m, Gatewood mall wing 6.0 m, west wing 5.5 m, courtyard block 6.5 m. The Gatewood ring roofs keep sunken flats (17.8 m) inside the hip crests (19.2 / 23.0 m).
- **East-block south wall.** It follows the user's sketch: from the courtyard SE corner it climbs a staircase of five identical 4.5 m segments (E, N, E, N, E in the 45° frame), then runs straight, parallel to the 1932 bar, to the 1929 wing.

Fixes from the independent review r01 (`review_r01/README.md`):

- **B1, F1:** the Gatewood portal bay was rebuilt. Arch piers, lintel, ring, keystone and tympanum now sit over a glazed entry, with a glazed side entry SW of the arch. Above them: a continuous floor-2 sill, two windows on floor 2 and two on floor 3. The duplicate wall box is removed.
- **F2, B10:** the pier beside the arch is solid. The corner stub is blank with the 2011 stone, and the ground-floor stone blocks sit on the piers.
- **B2:** the 1932 pavilion skin was replaced by edge pilasters, so the narrow flanking windows show.
- **B3:** the 1942 entrance has an open stone frame instead of a solid slab.
- **B4:** the entrance lettering sits on the name-panel face.
- **B5, F6:** the historic portal has a stone intrados through the recess, stone filling between the arch and the wall void, solid jamb reveals, carved rosettes on the ring, and an octagonal crest.
- **F5:** a window column was added on the exposed 1932 SW-end strip.
- **F7:** gutters, the 1932 eave fascia and downpipes are copper patina.
- **F8:** the spandrel panels use a diagonal bond texture.
- **B6, B7, B11:** sills, coping and hatches are lifted off the coplanar wall and roof tops.
- **B8:** the courtyard top band projects past the piers.
- **B9:** the unsupported band under the Gatewood mall eave was removed.
- **F10:** Gatewood floor rows and bands are aligned across the wings.
- **B12:** unused materials and images are purged, and the stale absolute packed-image path was made relative.

## r1 (2026-10-30)

The builder `modular/buildings/build_mechanical_engineering_second_pass.py` removes every first-pass object from `Asset_mechanical_engineering`, keeping `AssetRoot_mechanical_engineering`. The removed objects are:

- The FID857 and FID108 extrusions.
- The orthophoto-textured roof.
- The estimated floor slabs.
- The uniform window frames, glazing and sills.
- The R1 portal pieces, cameras, lights and lettering.

It then rebuilds the exterior:

- **1932 north wing:**
  - 19-bay mall facade with pilasters.
  - Basement, stone water table, two tall floors and a short top floor.
  - Herringbone spandrel panels, cornice and copper downpipes.
  - Entrance pavilion with the carved historic portal: arch ring, inner band, spring blocks, keystone, fanlight grid, engraved two-line name, transom and doors.
  - Crest panel and triple top windows.
  - Truncated-hip tile roof with LiDAR band widths, dark crown, terracotta vents, crown extension and junction box.
- **1929 central lab:** three floors plus basement with wide industrial windows, parapet with coping, flat roofs at 11.7 m, and a central red gable hipped at the SE end.
- **1942/1948 east wing:**
  - Two floors plus basement.
  - Two roof levels with a cross parapet.
  - Brick penthouse, light-court link and skylight hatches.
  - Glass-block entrance (position estimated).
- **Gatewood:**
  - Mall wing with GIS pilaster planes, the 2011 stone portal and a hipped roof.
  - West wing with an uneven hipped ring roof.
  - Courtyard block with LiDAR-traced walls, the south entrance recess, and a hipped ring rising to the traced light-well rim.
  - Low connector, east service block (aligned to the 1932 axis), brick rooftop enclosure, ribbed metal box and exhaust stacks.
- **Materials:** separate old and Gatewood brick, patterned brick, smooth and weathered limestone, dark bronze frames, blue-grey glass, warm entry glass, glass block, two clay tiles, three membranes, dark eave metal, metal panel, copper and terracotta.

The collection name, root object, local frame and placement origin are unchanged. The non-exported reference collections in the file (`ME_Previous_Solid_Reference`, `ME_R2_Archive_Unverified_FID108_Upper_Floors`, `ME_Unregistered_Plan_Study`) are untouched.

Draft iterations before saving included:

- Fixed clockwise-polygon roof inversion.
- Fixed walls suppressed by their own volume at recesses.
- Removed a pier and the water table that crossed the portal.
- Corrected the 1932 storey count from 4+basement to 3+basement after the 2015 photo comparison.
- Per-side roof widths and building-axis alignment after the user's top-view review.
- Corrected the courtyard and west-wing walls to the LiDAR edges.

Measured as MAE against the 2018 LiDAR, the roof error fell from 0.79 m (first draft) to 0.51 m (saved r1).
