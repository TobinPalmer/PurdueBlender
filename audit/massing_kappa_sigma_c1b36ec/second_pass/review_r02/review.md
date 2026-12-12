# Independent review r02 — Kappa Sigma, 308 North Street

Exact saved asset SHA-256 before and after visual review: `cf91ad68c907793d17a05c657991dc38a0371a98f077d083f5246a92c8e2701e`. Exterior **6.0/10**, interior **3.9/10**; overall **3.9/10**, the lower score. Neither separately reaches the requested 7.0 target; accepted is reserved for 10/10 on both. These are subjective visual judgments, not automated measurements. R01 scored 5.8 and 2.4 on an earlier hash. This revision improves both but still has material fidelity problems.

Fresh factory-startup Windows Blender 5.3.1 reopened the saved library, reporting 1,777 objects in the expected collection, no linked libraries or unpacked external images. The inspection script adds temporary interior lights and hides high objects for the cutaway; it never saves the asset. No master or placement/alignment inspection was performed.

## Observations and targeted fixes

* `hero_southwest.png`, `hero_southeast.png`, `entrance.png`, `roof.png` versus `../sources/308north_exterior_02_south_elevated.jpg`, `...03_southwest_oblique.jpg`, `...04_southeast_halftimber.jpg` and `...05_portal_terrace_closeup.jpg`: the recognizable gables, twin chimney breasts, terrace and half-timbering are present. However roof intersections show conspicuous dark triangular end faces and simplified joining. The entrance remains a flat fanlight and door with little of the photographed recessed arch and masonry detailing. Five-light ground-floor windows now have curved heads but appear applied and shallow; sash, glazing and surrounds remain simplified. Develop intersecting roof geometry and dormers, a properly recessed masonry portal, window reveals and the east gable's finer framing and brackets. The renders are dark, so fine material and color comparison is limited.
* `interior_dining.png`, `interior_billiards.png`, `interior_library.png`, `cutaway.png` versus source interior 01, 07 and 08: the dining grid, wainscot and tables and billiard table are progress, but their block furniture, featureless window glazing, simplified walls and proportions do not closely match the photographs. The library camera shows a sofa and cabinets, not the photographed full-height pine-paneled room with window blinds and tables; this view does not establish that that room has been faithfully built. Reconstruct photographed room finishes, openings, furniture and ceiling details, then supply clearer matched eye-level views.
* `interior_theatre.png` versus source interior 09 and 10: the wood vault and white framing are recognizable improvements over r01, but the room is narrow and schematic, with oversized dark side planes, block seating and missing photographic window/door and wall details. The builder notes that it occupies a connector rather than the full inferred footprint. Reconcile the room's proportions and visible elements against both photos before detailing it.
* `interior_stairs.png` shows a rudimentary open, estimated west flight. The revision notes acknowledge missing central/east stairs and split-level connections. Build coherent connections and landings where supported; identify conjectural circulation and private room arrangements explicitly. The cutaway only reveals the inspection slice and cannot prove complete circulation.

The research dossier identifies the rear lower walls, under-deck area, alley details and private floor plan as poorly documented; do not turn inferred openings and room positions into claims of fact. Basement omission follows the dossier. The source photos, cached orthophotos and LiDAR analyses support broad form but do not establish all details; r01 findings and revision notes were considered alongside the fresh views.

## Reproduce

From the repository root, under WSL with Windows Blender installed:

```sh
B='/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe'
D="$PWD/audit/massing_kappa_sigma_c1b36ec/second_pass/review_r02"
sha256sum modular/buildings/massing_kappa_sigma_c1b36ec.blend
"$B" --background --factory-startup "$(wslpath -w "$PWD/modular/buildings/massing_kappa_sigma_c1b36ec.blend")" --python "$(wslpath -w "$D/render.py")"
python3 "$D/evaluate.py"
sha256sum modular/buildings/massing_kappa_sigma_c1b36ec.blend
```

`evaluate.py` checks the exact hash and reproduces the recorded criterion scores; it does not independently derive visual fidelity. If the hash changes, the evaluator stops and the review is superseded.
