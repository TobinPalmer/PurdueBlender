STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/interior_layout.md: created full second-pass interior layout & glazing dossier (split-level floor elevations `+1.20 m` 1F, `+4.25 m` 2F-North vs `+5.35 m` 2F-SW, `+7.15 m` 3F-North, `+0.05 m` NW garage, and `-2.27 m` excluded below-grade walkout basement; 360-degree pinhole-calibrated `1F` Main Lounge & Re-Entrant Delta Foyer layouts; constrained NW Dining/Kitchen, South Egress Stair, NW Workshop Garage, and `1F-3F` 72-brother residential/study zoning; post-2023/2026 interior PBR palette & lighting schedule; exterior glazing visibility spec; and explicit gap/estimate register)
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/coverage_matrix.md: added 10-row Interior Evidence & Glazing Coverage block (`S01-S23`) and updated West `E03/E19` exterior row with newly discovered `S23` close-up
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/README.md: updated Section 4.6 (`Edge E03` 3 white `2x2` lower bays verified by `S23` vs `Edge E19` 2 narrow black Lounge windows in `S15/S19`) and Section 9 summary linking `interior_layout.md`, preserving all existing exterior dossier content
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/viewpoint_log.json: added 6 interior and glazing close-up viewpoints (`V13`-`V18`)
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/research_report.md: updated structured research report for interior evidence pass
- audit/massing_triangle_fraternity_8477ad9/second_pass/reference_index.json: indexed 7 new downscaled JPEG sources (`S17`-`S23`, `110-462 KB` each, total 23 indexed sources) with URLs, providers, capture dates, viewpoints, local paths, and SHA-256 hashes
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/interior_lounge_wide_south_and_east_bays.jpg: staged `S17` wide South view proving all 8 `E13` bays, `EXIT` door, piano, and black tray ceiling
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/interior_lounge_north_foyer_and_fireplace.jpg: staged `S18` wide North view proving L-shaped Lounge step (`Y=-223.2 m`), herringbone hearth floor, backlit Delta Foyer, and North Wing `1F` corridor portal
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/interior_lounge_west_wall_and_piano_nw.jpg: staged `S19` daylight West wall view proving outdoor trees/sky through `Edge E19` windows, bookcase, firewood column, and veined black-stone fireplace
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/interior_lounge_piano_study_zones_ne.jpg: staged `S20` dual-view composite of SE piano corner, study tables, and foyer sightline
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/interior_chapter_rec_room_drop_ceiling.jpg: staged `S21` secondary chapter/recreation room (`2x2` black acoustic ceiling, fan, slate-gray walls, recessed masonry windows)
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_courtyard_hc2023_glazing_and_entry.jpg: staged `S22` Homecoming 2023 close-up verifying `E13` lower roller shades, open transoms, and `E10/E12` white blinds
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_west_wall_e03_pilasters_and_windows.jpg: staged `S23` ground-level West wall close-up proving 3 consecutive unpainted buff-pilaster bays with white-framed `2x2` windows on `Edge E03`

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_triangle_fraternity_8477ad9\refs\verify_dossier.py"` -> `Sources: 23 Viewpoints: 18` and `ALL 23 SOURCE FILES & SHA256 HASHES VERIFIED OK`
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_triangle_fraternity_8477ad9\refs\solve_room_and_stage.py"` -> staged 7 JPEG sources `S17-S23` (`110-462 KB` each, all `<= 1600 px` long edge) with verified SHA-256 hashes; 3D interior pinhole calibration on `S17` (`RMSE = 6.25 px`, `f = 15.8 mm` equiv) locates South `EXIT` door at `X ≈ -283.3..-284.5 m` opening into the enclosed `E15-E17` South stair core and verifies all 8 `E13` bays inside the Main Lounge
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_triangle_fraternity_8477ad9\refs\query_tippecanoe_assessor.py"` -> verified private ownership (`PURDUE CHAPTER OF TRIANGLE`, Tippecanoe Parcel `79-07-19-176-048.000-026`, `Assessor2` `Record 257655208`, Purdue GIS `#6980` `PU_Occupie = "N"`) confirming zero public Purdue floor-plan or BEP evacuation diagrams exist

Unverified:
- Public architectural floor plans or interior photographs of the NW Commercial Kitchen/Dining Room (`1F`), private student bedrooms/study suites, and communal bathrooms (`2F-3F`) - privately owned fraternity house (`SOTRI`, `72` live-in capacity); bounds, floor elevations, window alignments (`S23` 3 dining bays on `E03`; `4.17 m` `E10/E08` & `1.663 m` `E13` modules), and rooftop exhaust penetrations (`S01, S02`) constrain these zones as explicitly labelled estimates in `interior_layout.md`
- Exact floor/wing location of the secondary `2x2` black drop-ceiling lounge in `S21` (deep masonry window reveals without `2x2` muntins and `~2.60 m` ceiling height match the daylight basement `Z = -2.27 m`, or alternatively an upper/rear study room)
- Close ground-level photography of the North parking-lot elevation (`Edge E08`, `28.83 m`) and recessed SW South wall (`Edge E18`, `8.27 m`)

Skipped (out of scope):
- Blender execution, `.blend` asset edits, builder scripts, `manifest.json`, and shared index files (research-only pass per launch instructions)

Concerns:
- **Split-level `2F` slabs are mandatory to avoid window-cutting:** the 1963 South/West Wing has a tall `3.52 m` Main Lounge (`Z_floor = +1.20 m`, ceiling `+4.72 m`), placing its `2F` slab at **`Z = +5.35 m`** (inside `E13` spandrel `4.65..6.41 m`), whereas the 3-story 1968 North Wing places `2F` at **`Z = +4.25 m`** (`E10` spandrel `3.83..4.89 m`) and `3F` at **`Z = +7.15 m`** (`E10` spandrel `6.64..7.95 m`). A single flat `2F` slab across both wings would cut straight through either `E13` (`1.45..4.65 m`) or `E10` (`4.89..6.64 m`) glazing.
- **`sp_render.py` `min_z >= 0.00 m` ground rule:** the real `-2.27 m` basement and sunken SE walkout patio (`S02, S07`) must remain excluded (`interior.scope_exclusions`) so `SP_Ground` stays flush at `Z = 0.00 m`.
