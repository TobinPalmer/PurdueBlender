# Independent second-pass review r01 — Zeta Tau Alpha

**Decision: fail; exterior 5.05/10, interior 1.90/10.** Exact 10.0 in both and all applicable gates are required. Exterior score uses the project’s 3/2.5/2/1.5/1 rubric; the separately stated interior rubric below is a reviewer-defined breakdown because the instructions specify no weighted interior rubric. Scores are judgment under incomplete evidence, not measurements. The lower scores explicitly account for missing source coverage, not proof that unseen areas are wrong.

Reviewed asset `/tmp/zta-revision-r01/zeta_tau_alpha.blend`, SHA-256 `4ad130645c8f8fe0e3478bf827836fa92a761db5ec102cdff15fc25d0dbf9134`; exact supplied first-pass baseline SHA-256 `1e9b54a032ac508e3e473e1757b6edce6ee8724b581c884d54e984572ed8a7af`. Native Blender 5.3.0 independently reopened the candidate and generated `front.png`, `detail.png`, `front_left.png`, `front_right.png`, `left.png`, `right.png`, `rear.png`, `roof.png` and `interior_cutaway.png`; `inspect.py`, `geometry.py`, `inspection.json`, `raycast.json` and logs document the process. The cutaway hides exterior objects solely in memory for inspection; it is not a saved asset revision. Oblique model images are approximate comparisons, not calibrated matches.

## Main findings

1. **Pediment:** The [official 2022 chapter photo](https://zetataualpha.org/uploads/card-images/AlphaThetaWeb2.jpg) and [public tour, 12 s](https://www.tiktok.com/@fetiiride/video/7487308251940277535) show uppercase Latin ZTA with pronounced serifs; the reopened `detail.png` shows sans-serif ZTA. Both have individual dark letters on the pale pediment, an improvement in placement over the old plaque, but the typography and relative spacing/scale require comparison with a clearer photo.
2. **Three upper windows:** The source photo shows one shuttered window per intercolumn span. Three assemblies are present, but their regular fine pane grid and blue color differ visually from the source; source image quality limits exact sash-light counts. They are surfaces applied in front of the shell, not actual openings. Independent evaluated-shell rays at the three glass centers hit brick (`raycast.json`); no modifiers cut the shell. Their centerline glass Y offsets from the first encountered wall are about **0.629 m, 0.190 m and 0.190 m**, respectively, in increasing model X order. The first ray hits a different shell face, so its greater gap may reflect a wall step as well as the assembly position; inspect and resolve the actual wall geometry before correcting. These are model-space separations along Y, not real-world measured offsets. Interior views cannot see out through these assemblies.
3. **Entry:** Tour 0–4 s shows a white door and surround, glazed transom and lantern; model `front.png` instead reads as a large dark rectangle with a blue strip. Restore source-supported entry details with accurate proportions once close images permit. The tour is not a dimensioned elevation.
4. **Whole exterior:** Front brick, pale portico and a dormered pitched roof are recognizable; three new windows and four columns are present. Rear/ends and upper roof have no registered comparable complete real views. Tour 52–60 s shows a courtyard brick face, but its precise orientation/connection is unregistered. No claim of specific hidden-side mismatch or a wrong dormer count is supported. `left.png`, `right.png`, `rear.png`, and `roof.png` show regular modeled runs that remain unverified. Obtain full independent views and dated overhead evidence.
5. **Interior:** The tour shows lounge/fireplace, dining with beams, Gold Room, study, bedroom and a short corridor; `interior_cutaway.png` and `inspection.json` show three plates, repeated generic lounge/dining furniture, bed objects and schematic stair/core. These are not registered to tour rooms. A source-grounded floor plan, room dimensions, floor assignments, wall partitions, circulation, stairs and hidden spaces remain unverified. No private room layouts should be invented. The video demonstrates selected appearance, not adjacency or current condition.

## Rubric and evidence

| Exterior criterion | Award / max | Primary deduction |
|---|---:|---|
| Openings | 1.50 / 3.00 | Layered windows, visible sash/color mismatch and poor side/rear coverage |
| Signature architecture | 1.25 / 2.50 | Serif lettering and entry details visibly differ |
| Proportions and roof | 1.20 / 2.00 | Overall recognizability; poorly supported roof/dormers and wing geometry |
| Materials and depth | 0.75 / 1.50 | Generic glazing and wall/window depth |
| Whole-building consistency | 0.35 / 1.00 | Missing matched end/rear/courtyard views |
| **Exterior total** | **5.05 / 10.00** | |

| Interior criterion, reviewer-defined | Award / max | Primary deduction |
|---|---:|---|
| Plan and rooms | 0.40 / 3.00 | Unregistered plates and generic furnishings, no verified partitions or plan |
| Circulation | 0.40 / 2.00 | Schematic corridor and stairs lack source registration |
| Identifiable tour spaces | 0.60 / 2.00 | Generic lounge, dining and bedroom proxies; no matched Gold Room or study |
| Finishes and defining features | 0.35 / 2.00 | Fireplace, dining beams, finishes not source-matched |
| Evidence coverage | 0.15 / 1.00 | One edited tour covers only selected spaces |
| **Interior total** | **1.90 / 10.00** | |

Each criterion has source and model-view citations plus deductions in `result.json`. Official photograph event 2022-09-10; 2025 tour source capture date unknown; mapped Street View April 2026 is distant and obstructed. Neither provides a full set of elevations, overhead roof, measured floor plan, or current condition. The published stable-ID dossier and `/tmp/zta-research-checkpoint/README.md` contain provenance, camera limitations, and source hashes; their model descriptions are not treated as real-building evidence. Purdue GIS [FID 773](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/773?f=pjson) supports identity, not detailed facade or interior accuracy.

## Gates and reproduction

Identity, saved-file reopen, expected scene/collection and portable packed image dependencies **pass**. Exterior reference coverage, absence of material exterior discrepancies, and interior source coverage/fidelity **fail**. Footprint/orientation/scale regression gate is **unverified** here: no prohibited master, marker, placement or alignment checks were performed; candidate/baseline shell comparison is the builder's separate artifact, not a survey or a completed alignment gate. Master integration is a separate coordinator/Tobin-only gate and **not checked**. Therefore the asset is not accepted.

Run `python3 /tmp/zta-independent-review-r01/evaluator.py` to hash the asset, sum the independently assigned criteria, and regenerate `result.json`. To reproduce saved-asset inspection and images, run `/home/tobin/purdue-upgrades.8wt01X/blender-native/blender-5.3.0-linux-x64/blender -b /tmp/zta-revision-r01/zeta_tau_alpha.blend --python /tmp/zta-independent-review-r01/inspect.py` and then the same command with `geometry.py`. These scripts write only scratch results and never save the blend. Evaluator scores are documented human visual judgments, not image-based automatic detection. Review outputs can be copied to `audit/massing_zeta_tau_alpha_af8a443/second_pass/review_r01/` by the coordinator; no repository or Git writes were made.
