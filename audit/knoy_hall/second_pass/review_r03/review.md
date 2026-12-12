# Knoy Hall r03 independent review

**Exterior 9.08/10 · Interior 9.04/10.** The revision is below the 10.0/10 threshold. The detached Lab 114 doors were removed and Stair B is substantially clearer. The inherited third-floor partition still crosses the Room 346 studio, and exterior source and finish gaps remain. [Evaluator result](result.json)

I independently reopened SHA-256 `b003087ec7dd04dddf2668775c0585bda5b135d784375cdc01080a98ac4d1291` in Blender 5.3.0. The exterior, interior and independent render metadata identify this same frozen library. The expected scene and export collection contain 215 objects, 197 meshes and 17 lights under the identity root, with no external libraries or unpacked image files. All 30 reference footprint wire vertices still match the r00 base. Four paving or exterior masonry meshes extend 0.05 m below paving grade, as in r02. [Reopen and opening probes](reopen.json) · [Independent render metadata](render_meta.json) · [Principal and roof views](ext_contact.jpg)

| Exterior | Award |
| --- | ---: |
| Windows and openings | 2.82 / 3.00 |
| Signature architecture | 2.29 / 2.50 |
| Proportions and roof | 1.87 / 2.00 |
| Materials, color and depth | 1.22 / 1.50 |
| Consistency across elevations | 0.88 / 1.00 |

The reopened pane schedule and blank-face checks agree with r02. The west core, south pier and recessed storefronts remain legible, along with the terrace steps and solar array. The east porch edge and letters, south exit hardware and west landing finishes remain simplified. Brick joints have comparatively even contrast, the tinted glass reads darker and more uniform than source photos, and the bright roofs lack some of the photographed surface variation. Contemporary unobstructed north and northeast close views remain missing. [East porch](../r03/details/match_p38.jpg) · [Letters](../r03/details/close_letters.jpg) · [West entrance](../r03/details/close_west_entrance.jpg) · [South exit](../r03/details/close_south.jpg) · [Roof](../r03/exterior/top.jpg)

| Interior | Award |
| --- | ---: |
| Floor levels and slabs | 2.88 / 3.00 |
| Layout follows evidence | 2.67 / 3.00 |
| Signature spaces | 1.72 / 2.00 |
| Materials, ceilings and lighting | 1.77 / 2.00 |

- **Stair B and circulation.** The stair now shows continuous risers, substantial support, and paired rails. The saved lights improve stair and corridor legibility. The stair landing has a strong hotspot, and a brighter corridor drops quickly into darkness beyond the nearest fixtures. L5 routing and the service-level geometry remain partly estimated. [Stair B](verify_stairB.jpg) · [Corridor](verify_corridor.jpg) · [Calibrated plans](../sources/p24_liu_cores_and_labs_calibrated.jpg)
- **Labs 106 and 114.** The blue test rigs and upright hose trainers make the two rooms recognizable from Purdue's photos. Instrument housings, detailed plumbing, accessories and equipment placement remain simplified. Rays from the earlier r02 camera hit two exact illustrative objects, `KNOY_Illustrative_Door_11` and `KNOY_Illustrative_Door_12`. The objects are absent from r03, and the same rays now reach the room or its equipment. [Lab 106](verify_lab106.jpg) · [Lab 114](verify_lab114.jpg) · [r02 and r03 saved ray probes](lab114_a719f0b5.json) · [r03 probe hits](lab114_b003087e.json) · [Purdue lab photographs](../sources/polytechnic_knoy_interior_labs_sheet.jpg)
- **Room 346.** The saved cyclorama, green floor and suspended lamps are present. The original camera's center ray reaches an inherited L3 partition at 0.008 m. An independent view to the west of that partition confirms the cove, while broader sampling finds the inherited wall still blocking much of the room. The source photograph shows more extensive open floor and production rig coverage. [Studio view](verify_346_partition_overlap.jpg) · [Saved ray probes](studio_camera_probe.json) · [Purdue lab photographs](../sources/polytechnic_knoy_interior_labs_sheet.jpg)

Clip the inherited partition around Room 346 and recheck the complete studio footprint and circulation. Match illumination, finishes and fixtures more closely to the real room references. The gate for complete current exterior reference coverage remains open. Campus placement and below-grade labs were outside this review.
