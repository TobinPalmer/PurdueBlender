# Wiley Hall · revision 03 · 13 December 2026

**Provisional solo assessment — exterior 9.7/10, interior 9.2/10.** The [independent r02 acceptance](../review_r02/result.json) covers the previous file. This rebuild addresses the [photographic regrade](../photo_regrade/README.md) and has no independent sign-off.

[Standalone asset](../../../../modular/buildings/wiley_hall.blend) · [Builder](../../../../modular/buildings/build_wiley_hall_second_pass.py) · [Inspection report](inspection_report.json)

SHA-256 `46cbb0f3ba43567126b66cc2b12e2c10c1a82b1d1096facafa468baedec98d49`

## Work and evidence

| Area | Change and comparison |
|---|---|
| Northwest pavilion | Added limestone stair cheeks, capstones, intermediate rails, uprights and door pulls. Compare [street photograph](../sources/sv_01_west_north_link.jpg), [earlier render](../photo_regrade/link.png) and [new render](renders/entry.jpg). |
| Other elevations | Reworked awning lips, sills, horizontal divisions and exterior stair rails. Cut actual [service openings](renders/north.jpg) through the receiving wall behind the three existing pairs of doors. Retained wing geometry, roof elevations and placement. |
| Student rooms | Rebuilt 267 modeled doubles across the two wings. Each has raised twins with three-drawer units, closet pairs, desk hutches, lamps, chairs, gathered curtains and bedding. Compare the [previous room](../photo_regrade/door.png) with the [door side](renders/door.jpg), [window side](renders/room.jpg), [workstation](renders/desk.jpg) and [narrow end bay](renders/end_bay.jpg). These are model counts, not a claim about the building's actual inventory. |
| Commons | The [historical photographs](https://jasonban.wordpress.com/about/) informed the patterned carpet, acoustic grid, perimeter lighting, vents, downlights, valances and window seating. See the [lounge](renders/int_02_south_grand_lounge.jpg), [window wall](renders/windows.jpg) and [reception millwork](renders/int_01_main_lobby_desk.jpg). |

## Remaining uncertainty

- **Exterior −0.3.** The [source inventory](../sources/source_index.json) includes partially obscured views. Individual court openings, service-door detailing and rooftop equipment still lack complete photographic confirmation.
- **Interior −0.4.** [Purdue Housing](https://www.housing.purdue.edu/my-housing/options/residence-halls/wiley.html) lists an approximate 14 × 16 ft layout. The sample east double remains about 12.1 × 14.6 ft clear. The existing window rhythm and corridor were retained. Of 534 closets, 468 use the published 4 ft width and 66 are narrower to clear doorways. The shortest is 0.70 m. The paired depths are 24 and 20 inches.
- **Interior −0.2.** The 2011 photographs support the visual treatment of the commons. Present-day finishes and exact furniture locations remain uncertain.
- **Interior −0.2.** Current photographs or measured plans are still needed to confirm the shared bath, laundry and kitchenette arrangements.

## Saved-file checks

Blender 5.3.1 reopened the file in separate background sessions for geometry checks and Cycles rendering. The [r02 verifier](../review_r02/verify_wiley_r02.py) supplied the same surface overlap and glazing tests, run here as a solo check. No overlapping faces were flagged at 5 mm or 6 mm, and none of 2,219 glazing samples were blocked. The file contains 115 meshes, 150 lights, one root and six packed images. No cameras, leaked objects, external libraries or unpacked file images were found.

The 38 views use temporary cameras and a review ground plane at 900 × 600, with 12 samples. Interior views retain the asset lights. The new closet obstructed one original eye point, so the east-room probe was moved into the aisle. The file hash was checked again after rendering.

[Rooms, pavilion and west facade](views_1.jpg) · [Courts, aerial, reception and lounge](views_2.jpg) · [Shared spaces and west room](views_3.jpg) · [Entrances, stair, utilities and east room](views_4.jpg)
