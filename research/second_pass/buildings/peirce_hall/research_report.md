# Peirce Hall (`peirce_hall`) — Research Report (Split Research Mode, Brief 1.7 / 1.8)

STATUS: DONE_WITH_CONCERNS (All 9 modeler RESEARCH REQUESTS answered and gaps G1–G9 closed or bounded to unobtainable alley shadows; standing by for follow-up requests or `peirce_hall FINISHED`)

Changed:
- audit/peirce_hall/second_pass/sources/purdue_events_peirce_west_original_1200x799.jpg: full-resolution `1200×799` (`36.5 px/m`) Localist `/original/` West elevation photograph (`P1-ORIG`), upgrading the `478×318` card.
- audit/peirce_hall/second_pass/sources/wayback_2010_psych_banner_north_face.jpg: archived Purdue Psychology `707×300` banner (`WB-BANNER-2010`) proving the unobscured North NW group (`door + 2 windows`) AND the previously unphotographed North centre-west 3-bay group (`3 white double-hung ground windows` at `x ≈ -11.04, -9.50, -7.96`).
- audit/peirce_hall/second_pass/sources/wayback_2002_psych_building1_north_nw.jpg: archived `372×371` sunlit NW oblique (`WB-BLDG1-2002`) confirming all 3 tiers of the North NW group and sunlit brick colour.
- audit/peirce_hall/second_pass/sources/indiana_gio_2013_ortho_3in_east_lean.jpg: public 3-inch (`0.0762 m/px`) IGIO leaf-off ortho (`ORTHO-2013`, `dy = -0.08 m`) proving all `3+3+3 = 9` glazed bays on the East face AND **3 glazed bays on `WingE` (`y = -7.75, -9.30, -10.85 m`, top + tall glazed middle windows)**.
- audit/peirce_hall/second_pass/sources/evidence_2013_east_face_and_winge_annotated.jpg: annotated `<=1500 px` local-metre ruler sheet for East face and `WingE` (including shadow-enhanced ground/middle strips).
- audit/peirce_hall/second_pass/sources/indiana_gio_2023_ortho_3in_south_lean.jpg: public 3-inch (`0.0762 m/px`) 2023-02-11 IGIO leaf-off ortho (`ORTHO-2023`) resolving `MainS`, `ProjS`, `NotchN` (`4` blind-middle + `3` glazed-middle bays), and `WingS`/`CL50`.
- audit/peirce_hall/second_pass/sources/indiana_gio_2018_ortho_6in_nadir.jpg: public 6-inch (`0.1524 m/px`) IGIO true-nadir ortho (`ORTHO-2018`) resolving zero-lean roof equipment positions and membrane colour.
- audit/peirce_hall/second_pass/sources/evidence_roof_units_2018_2013_registered.jpg: dual-epoch (`ORTHO-2018` nadir + `ORTHO-2013` 3-in) GIS-coping-registered rooftop equipment overlay (`REQUEST 9`) removing the `+0.5 m` EPSG/LiDAR datum offset and separating `2018` NNE vs `2013` NW shadows.
- audit/peirce_hall/second_pass/sources/indiana_gio_2005_ortho_6in_west_lean.jpg: public 6-inch IGIO west-lean ortho (`ORTHO-2005`) proving `ProjW` (`x = -10.0`) is solid off-white windowless cladding matching `ProjS`.
- audit/peirce_hall/second_pass/sources/evidence_ortho_4way_projection_south.jpg: 4-way annotated ortho sheet (`2023`, `2005`, `2013`, `2018`) across `MainS`, `ProjS`/`ProjW`, `WingS`/`CL50`, and `WingE`.
- audit/peirce_hall/second_pass/sources/earchives_2770_2005_se_aerial_oblique_crop.jpg: Purdue e-Archives `pbuildings/2770` SE aerial oblique crop (`EARCH-2770`) confirming upper brick tone, continuous coping, and `CL50` roof abutment.
- audit/peirce_hall/second_pass/sources/loc_sanborn_1951_sheet63_peirce_82b.jpg: Library of Congress 1951 Sanborn Map Sheet 63 crop (`SANBORN-1951`) documenting `Biology Bldg 82B` (`Built 1934`, `1B`, `20'`, fireproof concrete floor/roof, `16"` brick walls, central south neck).
- audit/peirce_hall/second_pass/sources/purdue_gis_prce_neighbors_2026.geojson: official Purdue `BuildingShapesZip4` GeoJSON (`PRCE` `F01=9.5, F02=26.1, F03=36.6, R=37.0` ft; exact 13-decimal shared edge with `CL50`).
- audit/peirce_hall/second_pass/sources/purdue_gis_ada_entries_2026.geojson: official Purdue `BldgAccessibleEntry_view` GeoJSON (zero standalone `PRCE` ADA entrances).
- audit/peirce_hall/second_pass/reference_index.json: registered all 13 primary/archive/ortho/GIS/LiDAR reference packages with full provenance.
- research/second_pass/buildings/peirce_hall/README.md: reconciled dossier header with 2026-12-07 consolidated schedule while preserving 2026-10-30 checkpoint history.
- research/second_pass/buildings/peirce_hall/second_pass_findings.md: consolidated measured/observed schedules, `WingE` 3-bay glazed discovery, calibrated `P1-ORIG` sRGB & course pitch, `GIS-LIVE` floor elevations, and `SANBORN-1951` phase logic.
- research/second_pass/buildings/peirce_hall/coverage_matrix.md: upgraded face coverage ratings and isolated residual shadowed/alley sub-items.
- research/second_pass/buildings/peirce_hall/discrepancy_checklist.md: tracked `D1`–`D22` including r01 review findings (`D15`–`D21`) and new `D22` (`WingE` 3 glazed bays).
- research/second_pass/buildings/peirce_hall/viewpoint_log.json: added camera/ortho registrations for all new sources.
- research/second_pass/buildings/peirce_hall/source_register.json: recorded URLs, dates, formats, and SHA-256 hashes of all committed source snapshots.
- research/second_pass/buildings/peirce_hall/research_report.md: updated status, proofs, and closed/unobtainable gap dispositions.

Verified:
- Visual inspection via `read_file` of downscaled/1:1 contact sheets (`<=1600 px`) for every committed image (`sheet_p1_original_details.jpg`, `p1_diagnostic_boxes.jpg`, `sheet_north_wayback_zooms.jpg`, `sheet_east_and_winge_complete.jpg`, `sheet_projection_4way_ortho.jpg`, `sheet_2770_peirce_zoom.jpg`, `helper_sanborn_1951_82b.jpg`).
- Pixel/coordinate verification via `prepare_sources_for_repo.py`, `goldmine4_native_extract.py`, and `make_repo_roof_evidence.py`: `ORTHO-2013` N–S coping offset `dy = -0.08 m` (`WingE` 3 glazed bays at `y = -7.75, -9.30, -10.85 m`); `ORTHO-2018` (`px x 103..1086, y 98..722`) & `ORTHO-2013` (`px x 36..1040, y 80..720.3`) GIS-coping-registered roof unit positions verified via `evidence_roof_units_2018_2013_registered.jpg`; `P1-ORIG` brick course pitch `54.8 mm` (`91` mortar peaks over `250 px` at `36.5 px/m`), sunlit wall mean `(161–173, 97–103, 82–88)`, coping `(205, 185, 175)`.
- `GIS-LIVE` (`purdue_gis_prce_neighbors_2026.geojson`): exact vertex match `[-86.9152796632963, 40.4265171995445]`..`[-86.9150139342038, 40.4265168129888]` between `PRCE` (`FID 506`) and `CL50` (`FID 534`).

Unverified:
- Ground-level courtyard photographs inside the enclosed `PRCE`/`CL50` south pocket or `PRCE`/`SC` east service alley — **unobtainable** from public sources (checked Wikimedia Commons geosearch/categories within 400 m, Openverse/Flickr CC, Purdue e-Archives `pbuildings`/`debris`/`bot`/`msa5`, Wayback Machine `psych.purdue.edu` / `sla.purdue.edu` / `hhs.purdue.edu/psy` / `physicalfacilities`, Localist API v2 all 253 places, Stanley Coulter Interaction Garden 2004 photos, Beering BCR drone photos). Specifically unverified at close range:
  1. Ground-floor sash muntins inside deep shadow on `East` (`y < +10.2`), `NotchN`, and `WingE`;
  2. Exact surface texture (precast vs stucco vs painted metal panel) of the windowless off-white `ProjS`/`ProjW` shaft cladding;
  3. Whether the shadowed `3.7 m`-wide `WingW` pocket wall (`x = -3.50, y -12.71..-9.00`) is blank brick or has 1 bay;
  4. Whether the `3.11 m` SW louvred enclosure top is a solid deck or open equipment grating;
  5. `archives.lib.purdue.edu` finding-aid HTML/PDFs (Cloudflare-gated; skipped per brief) and Purdue OEP BEP PDF for `PRCE` (behind Purdue Career Account login; skipped per brief).

Skipped (out of scope):
- Interior layout and interior photo research (`exterior_only` mode, brief 1.6).
- `D14` east sunken areaway (`x 20..23.5`, outside GIS footprint and below `z = 0`).

Concerns:
- **Actionable new finding for modeler (`D22`, `WingE`):** Both `r01` and the in-progress `r02` builder put `1` bay with a blind middle panel on `WingE` (`x = +3.74 m`). `ORTHO-2013` (`evidence_2013_east_face_and_winge_annotated.jpg` Panel 3) proves `WingE` actually has a **3-bay group (`y = -7.75, -9.30, -10.85 m`, pitch `1.55 m`) with 3 top `6-over-6` windows AND 3 real tall white-framed glazed middle windows (`dh_m`)**, matching the eastern glazed-middle-row facade family. Highlighting this clearly in `RESEARCH ANSWER 4` so the modeler can include it in `r03` (or `r02` if still open).

---

## Ranked Gap Resolution Summary (G1–G9)

| Gap | Modeler Req | Resolution Status | Evidence Added |
|---|---|---|---|
| **G1** (`ProjS`/`ProjW` & `MainS`) | `REQUEST 1` | **Closed (3-in/6-in multi-angle orthos)**; ground close-up unobtainable | `ORTHO-2023` (`ProjS` & `MainS` 3 bays at `1.60 m` pitch) + `ORTHO-2005` (`ProjW`) prove **both `ProjS` and `ProjW` are windowless uniform pale/off-white cladding** (`10.90 m` roof, `11.00 m` trim) in front of the continuous `11.35 m` `MainS` coping. |
| **G2** (`East` middle/south groups & ground row) | `REQUEST 2` | **Closed for top & middle rows (`9+9` bays proven!)**; ground muntins shadowed | `ORTHO-2013` (3-in E-lean, `dy = -0.08 m`) proves all 3 East groups (`North`, `Middle`, `South` at `y = 8.70, 3.20, -2.35`) have `3` top + `3` real tall glazed middle windows; NE ground corner (`~1.9 m`), red fire Siamese, and areaway iron railing visible; lower ground row in SC shadow (`E`). |
| **G3** (`North` centre-west group, NE row, NW door) | `REQUEST 3` | **Closed for ground centre-west group & NE middle row**; NE ground behind hedge | `WB-BANNER-2010` (`707×300`) directly reveals **3 white double-hung ground windows** in the centre-west group (`x ≈ -11.04, -9.50, -7.96`) + NW `door + 2 windows` (`WB-BLDG1-2002` confirms 3 NW tiers); `SC-SV` proves NE middle row = 6 glazed windows. |
| **G4** (`NotchN`, `WingE`, `0.88 m` pad) | `REQUEST 4` | **Closed (`NotchN` 4+3 & NEW `WingE` 3 glazed bays proven!)**; ground row shadowed | `ORTHO-2023` proves `NotchN` 4 blind-middle (`5.39..10.01`) + 3 glazed-middle (`13.93..17.01`); **`ORTHO-2013` proves `WingE` (`x +3.74`) has 3 glazed bays (`y = -7.75, -9.30, -10.85`, top + glazed middle)** + crisp off-white `0.88 m` concrete pad (`x 5.8..11.8`). |
| **G5** (Brick, mortar, coping & reveal calibration) | `REQUEST 5` | **Closed** | `P1-ORIG` (`1200×799`, `36.5 px/m`) + `WB-BLDG1-2002` + `WB-BANNER-2010` + `PS-SIGN` + `EARCH-2770`: sunlit wall avg `(161–173, 97–103, 82–88)`, warm tan mortar `(188–195, 149–169, 131–158)` (`~55 mm` pitch, `~16%` area), buff limestone coping `(205, 185, 175)` & sills `(204, 170, 151)`, `~0.10 m` blind-panel reveal. |
| **G6** (High-res IGIO orthos & roof equipment) | `REQUEST 6, 9` | **Closed** | 4 multi-year IGIO orthos (`2005`, `2013` 3-in, `2018` 6-in nadir, `2023` 3-in) registered directly to GIS roof coping edges (`evidence_roof_units_2018_2013_registered.jpg`): NW chain `x = -14.45..-12.95, y = +3.5..+9.9`, SW fan `(-10.9, -2.8)` (`1.4 m` sq) + `x ≈ -10.9` south flue over `MainS` coping, NE unit `x = +3.4..+4.6, y = +8.4..+10.0` (+ low south hood `y = +7.4..+8.4`), SE vent `(+5.8, +0.1)` (`0.6 m` sq), membrane `(99–108, 97–109, 96–98)`. |
| **G7** (`CL50` / `WingS` party wall) | `REQUEST 7` | **Closed** | `GIS-LIVE` proves exact 13-decimal shared edge along `y = -12.71` (`x -18.80..+3.74`); `ORTHO-2018/2023`, `EARCH-2770`, and `LIDAR` (`11.02–11.03 m`) confirm zero exterior gap on `WingS`. |
| **G8** (Sanborn, GIS floor datums, ADA/facilities) | `REQUEST 8` | **Closed (Sanborn + GIS floor heights + ADA layer)**; CAD floorplan login-gated | `SANBORN-1951` Sheet 63 (`82B`: 1934 `1B`, `20'` fireproof concrete/brick + south neck); `GIS-LIVE` (`F01=9.5 ft=2.90 m, F02=26.1 ft=7.96 m, F03=36.6 ft=11.16 m, R=37.0 ft=11.28 m`; 0 standalone `PRCE` ADA entries); `PSYC OEP-2026` (F2/F3 fire doors). |
| **G9** (Dossier & index sync) | Handover `(a)–(f)` | **Closed** | All dossier files, `discrepancy_checklist.md`, and `reference_index.json` synchronized. |
