STATUS: DONE

Changed:
- audit/knoy_hall/second_pass/sources/indiana_multiepoch_nw_ne_tw_proof.jpg: 4-panel multi-epoch State of Indiana 6-in leaf-off orthophoto proof (2005/2013 NW flight lines + 2023 SE flight line) visually confirming NE14 solid brick, NE16/18/20 3x/2x/1x strips, J15 walk, NW_13_14 L2-L4 strip span + L1 walk, and TW_10-13 solid base with 0 doors
- audit/knoy_hall/second_pass/sources/indiana_ortho_2013_2023_full_roof_comparison.jpg: side-by-side 2013 vs 2023 State of Indiana leaf-off full-roof comparison documenting all 8 roof zones, curbs, dome vents, walkways, and 24-to-28 PV upgrade
- audit/knoy_hall/second_pass/sources/flickr_3608643465_knoy_east_winter_elev.jpg: frontal leaf-off East winter elevation proving L4 D-face ribbon window under Penthouse, stepped RS21/32/43 risers, and R1-R3 pale vs R4/PH/TW dark copings
- audit/knoy_hall/second_pass/sources/earchives_pbuildings_2618_2634_aerial_and_b038.jpg: Purdue e-Archives pbuildings:2618 (2007 WSW helicopter oblique) and pbuildings:2634 (2005 KNOY B038 2-storey below-grade high bay)
- audit/knoy_hall/second_pass/reference_index.json: added 6 Round 4 sources (total 39 sources), logged negative searches, and updated N/NW/NE coverage status
- research/second_pass/buildings/knoy_hall/README.md: appended Round 4 N/NW/NE multi-epoch visual proof, L4 D-under-PH proof, 8-zone rooftop equipment schedule, official GIS sub-grade datums, and review_r01 reconciliation
- research/second_pass/buildings/knoy_hall/interior_layout.md: added official Purdue GIS FID 560 basement floor elevations (M = -10.4 ft / -3.17 m, B = -22.0 ft / -6.71 m), pbuildings:2634 B038 proof, Purdue IT Room Support rooms (145, 178, 202, 208, 242, 256, B019, B033), and review_r01 interior checklist notes
- research/second_pass/buildings/knoy_hall/coverage_matrix.md: created canonical exterior + interior coverage matrix in research dossier folder with Round 4 visual sources and reconciled Round 3b/4 D-face (8/18/28) and West-step (y=+4.85) figures
- research/second_pass/buildings/knoy_hall/viewpoint_log.json: created canonical viewpoint log in research dossier folder with 19 distinct ground, rooftop, webcam, helicopter, and off-nadir aerial camera poses
- research/second_pass/buildings/knoy_hall/discrepancy_checklist.md: created canonical discrepancy checklist mapping all first-pass items and every exterior/interior deduction from independent review_r01 (6.20 ext / 6.75 int, commit bdd5bec9e)
- research/second_pass/buildings/knoy_hall/research_report.md: updated Round 4 research report

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\fetch_indiana_historical_orthos.py` & `analyze_multiepoch_orthos.py` -> exported 2005, 2013, 2018, and 2023 State of Indiana leaf-off orthophotos (`di-ingov.img.arcgis.com`), confirming sunlit NE14 (0 windows), NE16 (3 bands), NE18 (2 bands), NE20 (1 band), J15 sidewalk, NW_13_14 L2-L4 bands stopping ~3.7 m SW of v14, and TW_10-13 solid brick base with 0 ground doors
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\hunt_aerials_gis_rooms.py` -> queried live Purdue ArcGIS `BuildingShapesZip4` (`FID 560`: `B=-22 ft`, `M=-10.4 ft`, `F01=0`, `F02=14.7`, `F03=29.4`, `F04=44.1`, `R=63 ft`) and `BldgAccessibleEntry_view` (`KNOY4` at `(-13.07, +14.98)` = `W_N` entrance, `KNOY9` at `(+7.47, -4.91)` = `ENT` entrance, 0 entries on `TW`), plus `roomsupport.it.purdue.edu` rooms `178`, `202`, `256`
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\fetch_umberger_aerials.py` & `fetch_cam_samples.py` -> verified `pbuildings:2618` (2007 WSW aerial), `pbuildings:2634` (`KNOY B038` interior), `ecn_cam34` (`2017_01_30_14.jpg`), and `flickr_3608643465` (L4 `D` strip under Penthouse)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\build_round4_sources.py` -> verified `build_knoy_hall_geometry.py` (`REV=r02`) face lengths and opening spans against Round 3-4 schedules and verified all 4 new snapshots are 246-363 KB (`<= 1600 px`)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\update_ri_and_vp_r4.py` -> validated JSON structure for `reference_index.json` (39 sources) and `viewpoint_log.json` (19 viewpoints)

Unverified:
- Close eye-level street-front photographs of `NW_13_14` and `NE16/NE18/NE20` (screened by mature street trees from Northwestern Ave; solid vs ribbon-glazed spans and floor bands are visually proven in 6-inch leaf-off 2013/2023 orthophotos, while individual mullion subdivisions within those spans rely on the universal `0.9144 m` / `3'-0"` `gateway2018_p24` vector CAD module and `KNOY 374/376` interior window photos)
- Digitized below-grade room partition plan for Upper Basement (`M = -3.17 m`) and Lower Basement (`B = -6.71 m`) (UA 141 physical archive folder not digitized online; below-grade geometry is omitted per brief 1.5 `sp_render` ground constraint)
- Unbuilt `r02` WIP builder edits (`glass_fix` partition clearance, cutaway renders, lab fit-outs) — no Blender run performed in research-only role

Skipped (out of scope):
- Editing `modular/buildings/knoy_hall.blend`, `modular/buildings/build_knoy_hall*`, `audit/knoy_hall/second_pass/status.json`, `HANDOFF.md`, `review_r01/*`, or running Blender (strictly modeler/reviewer scope per addendum section C)

Concerns:
- Leftover uncommitted changes exist in `audit/knoy_hall/second_pass/review_r01/` from the paused earlier reviewer session (superseded by Tobin's committed `review_r01/result.json` and `review.md` in `bdd5bec9e`); left untouched per addendum section A/C and excluded from `--paths`.
- Earlier split-session copies of `coverage_matrix.md`, `viewpoint_log.json`, and `discrepancy_checklist.md` also sit in `audit/knoy_hall/second_pass/` with slightly older Round 3a numbers (`D` `10/19/28` vs `8/18/28`, West step `y=6.67` vs `4.85`); canonical Round 4 versions are now in `research/second_pass/buildings/knoy_hall/` per addendum section C write set.
