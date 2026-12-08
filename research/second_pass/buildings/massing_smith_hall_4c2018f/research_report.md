STATUS: DONE_WITH_CONCERNS

Changed:
- audit/massing_smith_hall_4c2018f/second_pass/sources/ (17 JPEG snapshots, 3.49 MB total): saved downscaled public 2023 3-inch Esri/IndianaMap orthophotos, 2018 USGS 3DEP QL2 LiDAR heightmap and N-S/E-W cross-sections, Purdue Events contemporary 1200x798 North portal photograph, and Purdue e-Archives 1912-1978 ground/aerial/report scans
- audit/massing_smith_hall_4c2018f/second_pass/reference_index.json: indexed all primary sources S01-S16 with URLs, providers, licenses, capture/retrieval dates, viewpoints, pixel dimensions, byte sizes, SHA-256 hashes, and exhausted negative searches
- research/second_pass/buildings/massing_smith_hall_4c2018f/README.md: authored complete construction-ready exterior dossier (1913 Daggett + 1950 Kuhne-Simmons + 1972 Scholer 5-mass decomposition M1-M5, fitted 3DEP LiDAR roof planes/ridges/parapets/monitors, calibrated Z elevation table, per-face/per-floor opening schedules, Daggett sill-band & SMITH HALL limestone portal profiles, multi-view material/color map, exterior_only interior evidence & glazing support note, and gap register G1-G4)
- research/second_pass/buildings/massing_smith_hall_4c2018f/coverage_matrix.md: created facade/mass/feature by source coverage matrix across M1-M5
- research/second_pass/buildings/massing_smith_hall_4c2018f/viewpoint_log.json: logged 10 distinct camera/sensor positions VP-01..VP-10 (excluding duplicate crops such as Wikipedia File:Smith_Hall_3.jpg = pbuildings/1301)
- research/second_pass/buildings/massing_smith_hall_4c2018f/discrepancy_checklist.md: documented 4 ranked exterior discrepancies against baseline asset SHA 5639edb7ce7781bb709a8abb8b6bece54d660f839346af50afddc5b220ed5782 and `audit/smith_hall/preview_detail.png`
- research/second_pass/buildings/massing_smith_hall_4c2018f/research_report.md: final worker report in section 1.8 format

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_smith_hall_4c2018f\refs\run_lidar_and_wiki.py"` -> fitted 2018 3DEP QL2 LiDAR roof planes across 18,226 returns inside GIS FID 249 (M1 4-sided hip slopes 25.98-26.34 deg, RMSE 0.045-0.078 m, ridge Z=+14.87 m, twin south monitors Z=+13.28 m; M2 cross-hip Z=+8.86 m; M3 flat deck Z=+5.08 m, parapet +6.00 m, penthouse +7.73 m; M4 flat deck Z=+5.58/+5.07 m; M5 flat deck Z=+6.62-6.72 m, parapet +7.12 m, S vestibule +4.16 m, E dock +4.07 m)
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_smith_hall_4c2018f\refs\build_audit_sources_and_measurements.py"` -> verified 17 source JPEGs saved (3.49 MB total, max single file 1.18 MB) and calibrated vertical Z datums matching GIS F02=12.9 ft (3.93 m) within 0.06 m and R=16.4 ft (5.00 m) within 0.08 m
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_smith_hall_4c2018f --status` -> verified clean working tree scoped strictly to `massing_smith_hall_4c2018f` research write set

Unverified:
- Close contemporary ground-level photography of M5 West wall (`E45`, `38.79 m` facing Lilly-Smith mall), M5 East/South mullion subdivisions (`E35-E44`), and M2 South accessible door (`SMTH6` on `E26`) - not present in public Wikimedia Commons, Flickr, Purdue News/Events, or e-Archives collections (modeled from 1978 South aerial `S15`, 2023 3-inch ortho `S01`, GIS `S16`, and Scholer/Daggett bay modules; documented as Gaps G1-G2)

Skipped (out of scope):
- Interior layout research and `interior_layout.md` (`mode: exterior_only` per `buildings.json` and `AGENT_BRIEF.md` section 1.6; existing interior evidence and baseline `none` interior status noted in `README.md` section 7)
- Building `.blend` asset edits, builder scripts, and Blender execution (forbidden for research agent per `SESSION_2026-12-08.md` section C)

Concerns:
- Baseline asset `modular/buildings/massing_smith_hall_4c2018f.blend` has a single mesh `'Smith Hall'` with no `AssetRoot` empty, a uniform 12.0 m 3-story flat-roofed shell, and places the limestone `SMITH HALL` entrance on the West rear wall (`E45`) instead of the North front (`E09`); the second-pass modeler must parent all new geometry under an identity `AssetRoot` in `Asset_massing_smith_hall_4c2018f` while keeping campus world XY coordinates (`kind: massing`) and `min_z >= 0.00 m`.
