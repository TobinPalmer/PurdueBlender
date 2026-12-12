# Kappa Delta second-pass implementation checkpoint

Candidate: `modular/buildings/kappa_delta.blend`, SHA-256 `96ad1d8ee996da9774d5268bd28bee58e65637f5987eaa0099dfcbce2df95922`. Baseline `/tmp/purdue-five/62/input.blend` SHA-256 `46e35043eba672024ee1919473f936764755c2f253ce2108ce13b80ec09c6f67`. Saved by `modular/buildings/build_kappa_delta_second_pass.py`; it starts from a clean scene, preserves the asset and interior collection names and campus east/north basis, and does not alter placement.

## Evidence and implemented changes

Source set: original second-pass dossier and reference index at repository commit `9c9b23b`; Wells & Wells project photographs [project page](https://www.wellsandwells.com/copy-of-825-hilltop-drive), particularly the 2022-12-10 west aerial and the NW facade photograph (copies `reference_sw.jpg`, `reference_nw.jpg` in this folder). Refetched project page on 2026-12-12 to `wells_project_live.html`, SHA-256 `355d0e4117e4af84dd388b200ffba8af536b5fb30a282759293b628935a298b9`. The CAD-derived horizontal coordinates and photogrammetric vertical measurements are estimates reported in the dossier, not independently surveyed elevations.

Rebuilt the earlier rectangular shell using the documented SW/NW recesses, distinct front windows, NW porch, rear facade siding zones, SE open car bays, F1/F2/F3 elevations, one F2 foyer void, gables, chimney, partial dormers, a roof well and equipment, portal and stair. Interior common-room placements and selected furnishings use the research dossier's photo-informed zoning; internal partitions and bedroom layouts are not verified. Basement omitted, maintaining the project ground convention.

## Fresh-open verification

`render_probe.py` runs on each reopened exact file; `before_*.png` and `after_*.png` use identical orthographic cameras and studio material-color rendering. The four principal directions, two obliques, roof and top interior are included. These are matched model-to-model views; the available source photos have different perspectives and are not calibrated overlays. `before_probe.json`, `after_probe.json` and logs document the runs. Candidate exports `Asset_kappa_delta`, contains its `Schematic_Interior_kappa_delta` child, reports 1,265 mesh objects, no external image dependencies and min Z = 0.0 m. Overall bounds include the porch, eaves, steps and roof and are not a structural footprint survey. No master integration or geographic placement check was made.

## Known substantive shortcomings requiring further modeling before acceptance

- The perimeter hip/ridge loop is a simplified rectangular construction; SW and NW gable/roof intersections, raised tower eave, dormer bodies, attic and roof pitches do not fully match the photos. The front eyebrow is partly occluded by the current roof plane. The NE gables are absent.
- Masonry and roof surfaces are flat colors rather than the photographed running-bond brick and granular shingles. Segmental window heads are approximate; entry trim, door proportions, transom, sign text, decorative lanterns, dentil, railing details and the NW medallion need further refinement. SW raised entry terrace and ADA ramp/site walls are incomplete.
- Rear siding is a simplified flat material; no horizontal laps or battens; rear ground service details and complete SE parking interior are incomplete. SE upper bay spacing remains evidence-limited.
- Interior is still an explicitly schematic partial representation: there are no complete bedrooms, upper-floor circulation, interior ceilings, bathrooms, stair balustrades or finished room partitions. The straight approximation of the foyer stair does not reproduce the photographed curved stair. The F2 and F3 slabs need clipping to the articulated perimeter, and the F2 void needs a geometric review; door/window sightlines need independent inspection.
- Review renders are workbench previews; source-matched neutral-light perspective close-ups and an independent visual assessment remain outstanding. No 10/10 score, acceptance or publication is asserted. These discrepancies are material and should be fixed before attempting acceptance.
