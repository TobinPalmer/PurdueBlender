# Fairway county image review — 2026-12-11

## Finding and recommendation

The county export shows excavation immediately east/northeast of the old building, a substantial new spatial constraint absent from the July 22, 2025 NAIP. Long straight, connected, similarly narrow dark cuts are plausible foundation trenches, particularly A–B–C–D. Their exact wall faces cannot be identified reliably: dark shadow and sloped soil occupy substantial widths, and no continuous poured concrete/formwork is unambiguous at this resolution. The E–F–G cut looks like another trench with two legs, but its role (interior foundation, utility, temporary work, or different phase) is not established. Broad irregular graded earth, tracked soil and trench lips outside these axes are excavation, not evidence of an exterior wall. The old roof obscures the tie-in at D and E. Do not close A–B–C–D as a polygon or treat it as an as-built wall outline. For a provisional visualization only, position a candidate mass toward this work, use the following axes as loose guides, and explicitly mark its roof, wall offsets, full perimeter and tie-in as hypothetical; preserve the existing source/master pending a dated plan or finished orthophoto.

## Repeatable controls

The registered image is 1050 × 1050, north up, WGS84; coordinates below are approximate apparent trench-axis bends, not surveyed wall corners. Pixel x/y from image upper left, using the recorded outer extent and x/1050, y/1050 (pixel-center convention changes positions by <0.1 m). Pixels are approximately 0.100 m east and 0.131 m north. The image selection uncertainty is about ±5–10 pixels (roughly 0.5–1.3 m); the interpretation of a trench axis as a future wall adds an unknown offset, easily 1–2 m or more. Registration absolute accuracy is not independently checked, so these are not total surveyed error bounds.

| point | pixel x,y | longitude | latitude | observation |
|---|---:|---:|---:|---|
| A | 712,355 | -86.92685237 | 40.43220016 | northwest end of long northern cut, endpoint less certain |
| B | 849,382 | -86.92669107 | 40.43216837 | northeastern turn, obscured by dark trench |
| C | 801,528 | -86.92674759 | 40.43199648 | southeastern turn in broad shadow |
| D | 686,576 | -86.92688298 | 40.43193996 | southwest end, obscured by roof/works; especially uncertain |
| E | 626,481 | -86.92695362 | 40.43205181 | inner cut near existing building, obscured |
| F | 683,457 | -86.92688651 | 40.43208007 | inner bend |
| G | 704,399 | -86.92686179 | 40.43214836 | inner cut terminus; interpretation uncertain |

The clearly straight A–B and B–C runs are approximately 14.2 m and 20.0 m respectively along the displayed axes, not building dimensions. The outer cuts have approximately perpendicular trend, supporting deliberate layout, but excavation can be wider than foundation walls and the short southeast/southwest run merges into shadow. Orthophoto: `../county-ortho/206-county-true-2025.png` and registered extent JSON; enlarged crop: `excavation.png`.

## Dating and independent corroboration

County catalog names the source `Aerial2025_TrueCertifiedWGS84`; service layer is `INTIPP25_Property.sid`. Neither the catalog nor the service metadata inspected specifies acquisition day or revision. Portal creation 2026-02-21/22 UTC is publication metadata, not a flight date. July 22, 2025 NAIP predates visible construction, and the city permit dated November 20, 2025 is consistent with late-2025 or later work, but an exact imagery date and even the exact relation to the permit remain unverified. Treat the year as a catalog label, not independently established capture date.

The West Lafayette monthly city permit list identifies 27954, 1320 David Ross, “New 3-story addition - BYX/Fairway House”, $5m, 2025-11-20: https://d3n9y02raazwpg.cloudfront.net/westlafayette/a2b4913f-b24c-11ef-ab4b-005056a89546-cff30912-cddf-4b95-ab44-f6b7a2c8f869-1764618160.pdf . A county permit-number query for the same number returns an unrelated Lafayette Snowy Owl Commons six-plex; permit numbers are jurisdiction-specific and this record is not Fairway. City list supplies neither plan nor footprint.

The WLFI September 28, 2026 sampled video (`../fairway-2026-video/contact-sheet.jpg`, frames 006–031; https://www.wlfi.com/2026/09/28/purdue-byx-expansion-puts-focus-faith/) documents the expanded facility and shows interior gathering space and a ground-level exterior/courtyard, but has no overhead, scale, camera registration, or complete perimeter; it cannot validate these trench axes as completed walls or determine their heights/roofline. The earlier OSM geometry predates the permit (see `../fairway_permit_review/review.md`).

The prior county/city research did not locate a dated site plan or amendment; this review additionally checked the county service metadata and a targeted public search, which did not provide a usable plan. Direct city-site access previously returned 403. Exact revision, acquisition date, finished perimeter, elevation and as-built dimensions remain unresolved. Obtain city approved plans and revisions for the address/permit and a dated post-construction overhead, then reconcile their exterior faces with the site and survey control.
