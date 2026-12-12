# Independent visual review of NACC r05

| Revision | Exterior | Interior | Accepted at 10/10 each |
|---|---:|---:|---|
| r04 | 8.66/10 | 7.26/10 | No |
| r05 | **8.91/10** | **7.95/10** | No |

I reviewed the frozen r05 asset at SHA-256 `47869e33eeb142ebd6085cc45397634ba6acce8ef3824766e379cb58b9ed1304`. The new gable, fireplace wall and conference-room adjacency are visible in the exact renders. [Frozen asset](../r05_final/native_american_educational_and_cultural_center_nacc.blend) · [r04 review](../review_r04/review.md) · [Machine-readable r05 result](result.json)

## Exterior

- The exact street-height view now shows white clapboard under a full east rake where r04 showed a dark roof hip. This matches the major distinction in the Purdue tour. The model has a narrow dark-open band beneath the rake and retains a tall sash on the exposed main east return where it is absent in the source view. The projection eave supports, sash subdivisions and thin profile of the source trim remain simplified. [Purdue NAECC tour at 0:15](https://www.youtube.com/watch?v=DDTBffO3YEo&t=15s) · [Source, r04 and r05 comparison](comparisons/exterior.jpg)
- The Fifth Street sash sequence, raised arched entry, glazed wing and chimney still match the comparable features in the front photograph. Its door face, site grade, glazing finish, west and south opening details and separate garage remain weaker or inferred. [Purdue for Life Fifth Street photograph](https://purdueforlife.shorthandstories.com/westwood-wi23/assets/nPpSvZ0Xbx/_cj99685-2-2048x1404.jpg) · [Source, r04 and r05 comparison](comparisons/exterior.jpg) · [Official building description](https://www.purdue.edu/operations/emergency-preparedness/nacc/)

## Interior

- The fireplace now has a visible black TV, dark open mouth, running-bond masonry, the arch on the viewer’s left and recessed shelves on the viewer’s right. These changes resolve the most visible r04 discrepancies. The hearth opening is visually simpler, and the right shelf framing, upper stair structure, furniture and collection display remain different from the source. [Purdue NAECC tour at 0:20](https://www.youtube.com/watch?v=DDTBffO3YEo&t=20s) · [Tour at 0:25](https://www.youtube.com/watch?v=DDTBffO3YEo&t=25s) · [Source, r04 and r05 comparison](comparisons/interior.jpg)
- The conference table is now in a corner with perpendicular tall sash and timber trim, closer to the filmed room than r04’s upper east extension placement. The exact render shows two close ceiling globes, bare sash, simple seat profiles, and a blank wall where the source shows art. The exact geographic room assignment remains inferred and the former conference projection is now mostly empty in the cutaway. [Purdue NAECC tour at 1:06](https://www.youtube.com/watch?v=DDTBffO3YEo&t=66s) · [Exact upper-floor cutaway](../r05_final/renders/11_upper_floor_cutaway.jpg) · [Source, r04 and r05 comparison](comparisons/interior.jpg)
- The windowed projected space still labeled as the map room has a timber ceiling and pale walls. The filmed space beside the living area has muted green walls, maps and a light painted ceiling. The 2026 Purdue directory supports the room program and room-level assignments, while exact room outlines, private closets and fit-out remain unverified. [Purdue NAECC tour at 0:43](https://www.youtube.com/watch?v=DDTBffO3YEo&t=43s) · [Tour at 1:01](https://www.youtube.com/watch?v=DDTBffO3YEo&t=61s) · [Official building directory](https://www.purdue.edu/operations/emergency-preparedness/nacc/) · [Source, r04 and r05 comparison](comparisons/interior.jpg)

## Exact file checks

Blender 5.3.0 reopened the exact file and rendered independent review angles. The original asset collection is reachable and the root is at `(0, 0, 0)`. There are 340 nonempty meshes and no external libraries or unpacked file images. The 20-point archived footprint is within 0.00000638 m of the saved foundation vertices. All 27 targeted rays produced the expected result, including the left arch clearance and wall above it, east gable, tall conference sash aperture, dark firebox mouth and backing, and the exposed TV surface. [Fresh reopen log](fresh_open.log) · [Exact inspection data](reopen_report.json)

The six sampled wall and foundation volumes and the new living-room arch are manifold. The r05 thick main roof mesh has six boundary edges after removing the east hip faces. Its replacement gable is a single siding face with three boundary edges. The exact east render shows this roof junction as a dark band under the rake. [Exact inspection data](reopen_report.json) · [Independent east render](renders/review_east_tour_match.jpg) · [Scoring and exact-hash evaluator](evaluate.py)
