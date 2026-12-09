STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_house_301840872_582df9d/interior_layout.md: created second-pass interior layout and through-glazing dossier covering orthogonal building-local coordinate transform `(u_W, v_S)` on `FID 783`, 4-level floor/ceiling datums (`L1` `+1.02 m`, `L2` `+4.85 m`, `L3` `+8.05 m`, plus documented below-grade Basement at `-1.65 m` omitted per `sp_render.py` ground constraint), `~18,000 GSF` reconciliation, public floor-plan status, room-use zoning (`Rooms 101–109, 201–225, 301–303, B01–B03`), interior material/lighting PBR palette, through-glazing prescriptions, baseline interior discrepancies, and explicit gaps
- research/second_pass/buildings/massing_house_301840872_582df9d/coverage_matrix.md: added 10-row Interior Coverage Matrix block cross-referencing levels, rooms, basement documentation, and through-glazing against `S03, S13–S24`
- research/second_pass/buildings/massing_house_301840872_582df9d/README.md: linked companion `interior_layout.md` and updated Section 7.3 to reflect `AGENT.md` 10/10 exterior + interior scope while preserving all exterior dossier schedules and measurements
- research/second_pass/buildings/massing_house_301840872_582df9d/discrepancy_checklist.md: updated Row 12 to specify full 3-level above-grade interior upgrades (`Z = +1.02, +4.85, +8.05 m`) and through-glazing treatments per `interior_layout.md`
- research/second_pass/buildings/massing_house_301840872_582df9d/research_report.md: updated structured report for the 2026-12-09 interior evidence pass
- audit/massing_house_301840872_582df9d/second_pass/reference_index.json: indexed `S17`–`S24` (`24` total sources) with URLs, providers, capture/retrieval dates, interior spaces/glazing covered, campus XYZ viewpoints, pixel dimensions, byte counts, and SHA-256 hashes
- audit/massing_house_301840872_582df9d/second_pass/sources/s17_l1_formal_dining_hall_2018.jpg: staged 2018 L1 Formal Banquet Dining Hall multi-angle plate (twin 12-light chandeliers, `u_W=6.90 m` structural pilasters & beam, driftwood plank wall, white mini-blinds, `16-lite` French doors, slate tile, espresso banquet tables)
- audit/massing_house_301840872_582df9d/second_pass/sources/s18_l1_kitchenette_and_commercial_kitchen_2018.jpg: staged 2018 L1 honey-oak Resident Kitchenette (`with stainless rolling counter shutter & 3 Airpots`) and Commercial Kitchen 4-well steam table & range
- audit/massing_house_301840872_582df9d/second_pass/sources/s19_basement_bum_lounge_and_binder_room_2018.jpg: staged 2018 Basement `"The Bum"` Lounge (`high hopper windows, Lally column, tufted leather sectional`) and attached `"Binder Room"` (`45-deg B&W checkerboard tile, study counter, chalkboard, binder shelves`)
- audit/massing_house_301840872_582df9d/second_pass/sources/s20_l2_study_bedrooms_and_daybed_2018.jpg: staged 2018 L2 `"3-Man"` & `"4-Man"` Study/Dressing Suites (`painted CMU wall, paired sash with white 1-in mini-blinds & floral valances, espresso desks/dressers/wardrobes, single shared twin daybed`)
- audit/massing_house_301840872_582df9d/second_pass/sources/s21_l3_cold_air_bunk_dormitory_2018.jpg: staged 2018 L3 `"Cold Air"` 80-bed top-floor dormitory (`cherry strip hardwood floor, ~40 2-tier oak bunks, blackout curtains`)
- audit/massing_house_301840872_582df9d/second_pass/sources/s22_archival_debris_and_panhellenic_interiors.jpg: staged 1961/1966/1990 *Purdue Debris* interiors (`SE Formal Living Room brick fireplace hearth & mantel, draperies, 1990 addition suite`) and 2025 Panhellenic `"do good"` plank wall
- audit/massing_house_301840872_582df9d/second_pass/sources/s23_through_glazing_inspection_east_and_south.jpg: staged 1:1 native-pixel through-glazing plate (`E09` frosted dormer fanlight, `E09` transom warm Grand Foyer chandelier glow, `E11` sheer door curtain, `E13/E00` white horizontal mini-blinds & `2700K` lamp glow)
- audit/massing_house_301840872_582df9d/second_pass/sources/s24_calibrated_interior_zoning_and_section.jpg: staged calibrated 4-level interior zoning plans (`L1, L2, L3` + Basement reference) and E–W vertical slab-vs-window clearance section on `FID 783`

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301840872_582df9d\refs\update_s24_and_ref_index.py"` -> verified all `32` `L1` and `L2` interior-to-exterior partition coordinates clear every `FID 783` exterior window and door opening (`min clearance = 0.380 m` on `L1`, `0.560 m` on `L2`); updated `reference_index.json` (`24` sources)
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301840872_582df9d\refs\verify_interior_dossier.py"` -> `PASS: 24/24 reference_index paths verified (22 SHA-256 checked, max new S17..S24 size = 322123 bytes); all 5 dossier markdown files present.`

Unverified:
- As-built architectural CAD or fire-evacuation floor plans (`SODG.html` in Purdue GIS is a non-public internal path and private Greek chapter houses are excluded from Purdue's public BEP portal) - internal stud-wall stationing (`u_W, v_S`), exact `L2` suite count (`~20–23`), and internal stair/gang-bathroom footprints are bounded architectural estimates (`[Est]`)
- Direct interior photographs of closed-door private/secondary rooms (`108` House Director's Suite, `109` NE Parlor, `107` NW Pantry/Office, and `224/225` `L2` Gang Bathrooms)
- Ground-level photography of the North parking-lot exterior wall (`Edge E03`) and close ground-level photography of West rear lower (`L1`) sills behind the ADA ramp (`Edges E01–E02`) from the exterior pass

Skipped (out of scope):
- Blender execution, `.blend` asset edits, and builder script edits (strictly forbidden for second-pass research agents)

Concerns:
- Current first-pass asset (`SHA 3db02b872bef...`) places schematic floor slabs at `Z = 0.18, 3.60, 7.20 m`, slicing straight through `L1` windows (`1.95..3.92 m`), `E09` transoms (`3.20..3.85 m`), and `L2` windows (`5.45..7.72 m`); builder must relocate slabs to `Z = +1.02 m` (`L1`), `+4.85 m` (`L2`), and `+8.05 m` (`L3`).
- Real Basement (`"The Bum"` & `"The Binder Room"`, `Z ≈ -1.65 m`) must NOT be modelled below `Z = 0.00 m` because `sp_render.py` places `SP_Ground` at `min_z` of `Asset_<id>`; keep all geometry strictly at `Z >= 0.00 m` and back the above-grade `Z = +0.25..+0.85 m` basement hopper windows with shallow `Z >= +0.02 m` interior shadowboxes.
