# Potter r09 — implementation checkpoint

Baseline r08 was verified against the current `origin/master` asset pointer, SHA-256 `2f19190a875c66f17428fd86e51e61000cb45ace7d2c7a637852e0e54aa2b70a`.

Candidate `potter_engineering.blend` SHA-256 `25497dfc6de2b674fdf25adffb8809514e4a397fd01dc9fdf2dfaaab30d0b608`. From r08, the straight crossing pipe alone is translated +1.30 m in X and -0.20 m in Z to separate it from the two mains and strip lights. Its routing and unconnected ends remain estimates; neither the routing nor its new position is established by the 2016 photograph. Hanger contacts were not edited. No fixture, pool or exterior edit was made.

Fresh-open Blender 5.3 verification in `fresh_open.json` checks evaluated world-space mesh triangle crossings for the cross pipe against all collection meshes with overlapping bounding boxes; none found. Vertical bounding-box separation from the dark main, pale main, and conduit is respectively 0.190, 0.160, and 0.279 m. This proves those pairs are separated, but triangle tests alone do not exclude complete containment in other objects, and sampled vertex distances are not global minimum distances. It does not certify other service contacts or endpoints. Asset collection has 176 objects and identity root; no linked libraries or unpacked file images were detected. `room254.png` is rendered after reopening the exact candidate, SHA-256 `39b905ff8bb60d19376312102555d92d33018a7d9a1f1c6c98c976eae0750498`. Render camera is inherited and approximate.

The 2016 study (https://engineering.purdue.edu/~frosch/Renderings/Masterplans/POTR%20Study.pdf), PDF p.60 (printed p.48), says finished floor is approximately two feet above grade; PDF p.64 (printed p.52) describes the SE entrance above the adjacent alley and south hardscape and a series of stairs. These statements do not locate measured stair-level elevations, establish tread count, or provide a side view. The SE stair remains unresolved and unchanged. A text search of the local study for southeast entry/stair/elevation terms did not produce a measured SE stair level; image-only content was not exhaustively examined and no archive search is claimed.


Open the frozen r08 library in Blender 5.3 and run [build.py](build.py) with a separate output path after `--`. Reopen the saved output to run [verify.py](verify.py) and [render.py](render.py). Independent review is pending.
