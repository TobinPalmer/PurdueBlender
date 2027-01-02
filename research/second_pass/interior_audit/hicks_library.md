# Hicks Undergraduate Library (HIKS): interior audit

**Plan fidelity 4.4/10 (ground and basement only).** The long stepped outline, two subterranean floors, broad ground-floor reading area and two basement stack blocks are recognizable. The saved model omits most of the enclosed basement and much of the ground-floor room and circulation layout. The small pavilion is present and detailed, but excluded from the score because its available plan is undated.

Reviewed 2027-01-01. Grade only, no asset changes.

- Asset: `modular/buildings/hicks_library.blend`, SHA-256 `6e392804038c61d6d24a0ba44c7dc7baa0a0a6bf83dcceeb38c6d83e462bf14c`.
- Method: inspected saved visible geometry, horizontal cuts at z = -8.0, -4.0 and 1.4 m, and clipped top views. The saved asset opens with a newer-file warning in Blender 5.0.1; no file was resaved.
- Primary evidence: Purdue's [Building Emergency Plan](https://www.purdue.edu/operations/emergency-preparedness/hiks/) and its published 2026 [ground](https://www.purdue.edu/operations/emergency-preparedness/wp-content/uploads/sites/3/2026/03/HIKS-G-EES-scaled.png) and [basement](https://www.purdue.edu/operations/emergency-preparedness/wp-content/uploads/sites/3/2026/03/HIKS-B-EES-scaled.png) drawings. These show room and circulation geometry, not measured construction details. Purdue's [September 2022 Board exhibit C](https://www.purdue.edu/bot/meetings/past-meetings/2022/09.%20oct/pfc/Libraries%20Study%20Space%20Reno.pdf) is historical context for book removal, not proof of today's stock or exact stack spacing. The undated third-party pavilion sheet was used for context only.

| Severity | Where | Plan shows | Saved model has |
|---|---|---|---|
| Critical | Basement | Several enclosed room groups in the central and eastern parts, connected by circulation around them | A perimeter and two stack banks; essentially open floor beyond them. The main interior rooms, doors and circulation divisions are absent |
| Critical | Both lower levels | Separate perimeter stair enclosures connected to the lower floors | Central pavilion flights are present, but the lower-level perimeter stairs and landings are not represented as distinct functioning geometry |
| High | Ground floor, perimeter and north side | A run of individually enclosed small rooms and several larger suites with internal divisions | Sparse partition runs, simplified large bays and open perimeter areas instead of most of those rooms |
| High | Both lower levels, restrooms | Two distinct ground-floor fixture and room groups, and one basement group | Outline offsets, but no corresponding enclosed restroom layouts |
| High | Lower levels, vertical cores and connector | Central lift elements and a separate north-side connection as part of the lower-level plan | Ground model has two central lift door/core groups; the basement has no corresponding visible core enclosure. An older Stewart connector object is hidden and excluded from render, not part of the active geometry |
| Medium | Ground floor, reading hall | A broad open hall with a column grid, edge bays and an irregular transition into the eastern rooms | Broad hall and grid read correctly, but repeated furniture arrays substitute for much of the modeled spatial differentiation; furniture positions were not scored |
| Medium | Lower-level perimeter | Stepped outline with more small offsets and bays, including a rounded south projection | Main steps are recognizable, but recesses and protrusions are reduced to fewer square offsets |

## What matches

- The pavilion over a large ground floor and a deeper basement, rather than an above-grade tower or a missing basement.
- The central paired pavilion flights, a broad columned reading hall and two large west-side compact stack blocks. The stack blocks are treated as a match at the block level only.

## Limits

- Ground and basement topology only. The published sheets do not support measured wall, floor or railing dimensions, current furniture placement, or a code/accessibility sign-off. The model was not checked for circulation or evacuation use.
