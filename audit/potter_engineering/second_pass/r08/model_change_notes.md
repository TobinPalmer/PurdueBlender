# Potter Engineering r08

Blender 5.3.0 reopened the saved library with SHA-256 `2f19190a875c66f17428fd86e51e61000cb45ace7d2c7a637852e0e54aa2b70a`. The export collection, identity root, and standalone dependencies passed the reopen check. [Fresh-open checks](fresh_open.json)

Room 254 now shows light and dark service pipes, a crossing pipe, conduit, and hangers beneath the waffle ceiling. The 2016 study photograph confirms these types of exposed services. Routing and dimensions are estimates. Room 256, the pool, the mechanical-suite stair and lab equipment still need further work. [2016 study, p. 232](https://engineering.purdue.edu/~frosch/Renderings/Masterplans/POTR%20Study.pdf#page=232) · [Photo excerpt](../sources/study2016_potr_labs_interior_sheet.jpg) · [r07 Room 254](renders/baseline_review_254.png) · [r08 Room 254](renders/review_254.png)

The southeast exterior stair remains open for revision. The reference shows a deeper flight and lower roadway than the modeled three intermediate risers. The LiDAR samples establish the broad site grade, while tread elevations and the roadway tie-in still require a side view or measured levels. The existing render plane at z=0 would obscure any tread geometry below it. [Entrance photo](../sources/purdue_exterior_full_potr_dscf1157.jpg) · [r07 grade analysis](../r07/south_grade_lidar.json)

To reproduce the addition, run the r08 builder in Blender 5.3 with the frozen r07 asset and a separate output path after `--`. Use `render_room254.py` with the input asset and output PNG after `--` to reproduce the matched comparison. Both camera records identify the exact rendered asset hash. Independent review is pending.
