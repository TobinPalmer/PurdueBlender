STATUS: DONE_WITH_CONCERNS

Changed:
- audit/hicks_library/second_pass/sources/wilcox15_ne_1920x1278.jpg: 1920x1278 full-resolution original of PHYS23_NE (EXIF 2015-06-03, Rebecca Wilcox / Purdue University)
- audit/hicks_library/second_pass/sources/lib17_west_1200x1200.jpg: live-recovered 2017 frontal West face photo (1200x1200, Purdue Libraries news IMG_2087.jpg)
- audit/hicks_library/second_pass/sources/earchives_pulibraries_146.jpg: 1982 S face colour view from State St (Purdue Libraries ASC)
- audit/hicks_library/second_pass/sources/earchives_pulibraries_150.jpg: 1982 elevated frontal S face, roof, berms, and State St sunken court (Purdue Libraries ASC)
- audit/hicks_library/second_pass/sources/earchives_pulibraries_151.jpg: 1982 WSW near-frontal W face (Purdue Libraries ASC)
- audit/hicks_library/second_pass/sources/earchives_pulibraries_198.jpg: 1982 SSE sharp B&W view of S face, E slot, soldier courses, and control joints (Purdue Libraries ASC)
- audit/hicks_library/second_pass/sources/earchives_pulibraries_203.jpg: 1982 ENE Centennial Mall plaza context view of W/S faces (Purdue Libraries ASC)
- audit/hicks_library/second_pass/sources/earchives_pulibraries_205.jpg: newly oriented 1982 NNE view of the North face looking WSW toward Stone Hall (Purdue Libraries ASC)
- audit/hicks_library/second_pass/sources/earchives_pulibraries_206.jpg: 1980 Walter Scholer and Associates architectural rendering, design intent only (Purdue Libraries ASC)
- audit/hicks_library/second_pass/sources/earchives_pulibraries_147_149_foyer.jpg: derived 1590x602 sheet of 1982 foyer photos 147 & 149 corroborating W/E S-end double doors and N stairwell windows on knee wall
- audit/hicks_library/second_pass/sources/purdue_hiks_g_ees_2026.jpg: downscaled 1600x864 JPEG of March 2026 Purdue Emergency Preparedness HIKS Ground plan confirming State St stair drum
- audit/hicks_library/second_pass/sources/evidence_zooms_all_faces.jpg: 1590x1044 4x shadow-lifted verification sheet proving N, S, and W opening schedules and sloped-paver slot sills
- audit/hicks_library/second_pass/reference_index.json: registered all 12 new sources with SHA-256, dates, viewpoints, and credits; corrected PHYS23_NE date (2015-06-03) and coping note; relabelled ESRI_Z20_Z21 ~110 m source copy
- research/second_pass/buildings/hicks_library/viewpoint_log.json: added calibrated viewpoints and homography/camera metadata for all registered photos
- research/second_pass/buildings/hicks_library/coverage_matrix.md: updated full 4-face coverage matrix and remaining minor uncertainties
- research/second_pass/buildings/hicks_library/discrepancy_checklist.md: resolved D1, D2, D3, D4, D5, D6, D10, D11, D12, D16, D17, and added resolved D18 (control joints); kept D9 open with 2026 operational findings
- research/second_pass/buildings/hicks_library/README.md: updated Section 9 with complete 4-face opening schedule, brick-course & photogrammetric measurements, material/coping specs, and site bounds
- research/second_pass/buildings/hicks_library/research_report.md: updated status after closing Gaps G1–G3, G5, G7, G8 and resolving W/S/2026 evidence to public limits (G4, G6)

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\hicks_library\refs\write_json_and_fix_sheet.py` -> all 12 source JPEGs <= 694 KB, SHA-256 verified, valid JSON written to `reference_index.json` (20 entries) and `viewpoint_log.json` (11 entries).
- Brick-course autocorrelation and vertical calibration on `LIB17_WEST` (`4.80 m = 402.0 px`, `5.70 px/course` = `67.7 mm` modular course, `70` courses + `0.06 m` coping = `4.80 m`) -> opening head `z = 2.48 m`, soldier lintel `z = 2.48..2.68 m`, knee-wall height `0.66 m` (`7` running courses + `1` vertical brick soldier cap), outer berm crest `z = 1.87 m`, sloped-paver slot sill rising to `z ≈ 2.10–2.12 m` at recessed glass.
- 1D projective cross-ratios and 3D `Cam_HIKS_08` ray intersections across `WILCOX15_NE`, `EA205_N`, `EA150_S_AERIAL`, and `LIB17_WEST`:
  - `Pier 1` E outer corner agrees to `0.005 m` between `EA205_N` (`+4.404 m`) and `WILCOX15_NE` (`+4.399 m`).
  - Recess return depths agree across E (`0.73–0.80 m`), W (`~0.75 m`), and N (`0.73–0.80 m`).
  - `1 m` orthophoto grid + March 2026 `HIKS-G-EES` confirm State St sunken court and round stair drum lie at `y ≈ -22.5..-31.0 m`, completely south of the `y = -14.76 m` asset boundary.

Unverified:
- Post-1982 photograph of the South (Mitch Daniels Blvd) exterior face — unobtainable on public sources (searched Wikimedia Commons API, Purdue e-Archives CONTENTdm across all collections, Purdue News/Operations/Stories/Libraries, Wayback Machine, GMB, Scholer [SSL cert error], Purdue Exponent [HTTP 429], Flickr; Mapillary v4 requires auth token). 1982 `EA150`/`EA198`/`EA146` S-face slots and `2 | double door | 2` schedule are verified and corroborated by 2015 E and 2017 W motif survival.
- Post-August-2026 berm finish (`D9`) — Purdue Operations notices (`2026-04-30`, `2026-05-18`) confirm phased closures through Aug 7, 2026, and Nov 2026 `current-construction` no longer lists HIKS masonry, but no post-August-2026 exterior photo or public bid/as-built drawing exists on open web sources to prove whether metal coverings were installed.

Skipped (out of scope):
- Underground interior room layout and Stewart Center tunnel (`AGENT_BRIEF.md` 1.6 exterior-only mode).
- Blender asset/builder files and `F13` scene parenting (`AGENT_BRIEF.md` 1.7 modeler write set).

Concerns:
- **North recess design correction (Request 4 / `D5`):** Both `EA205_N` (1982) and `WILCOX15_NE` (2015) + `EA147_149_FOYER` + `ESRI_Z20_Z21` prove the North recess has **no door** and **no north-notch walk** — it has two `1.42 m` (7-brick) full-depth brick piers (`x ≈ -4.48..-3.06` and `+2.99..+4.41`) dividing `3 | 4 | 3` fixed window bays over a `~0.66 m` brick knee wall, facing unbroken green lawn (`evidence_zooms_all_faces.jpg`). Note that `review_r01` had assumed a central N door from the grazing `WILCOX15_NE` view alone; `EA205_N` and `evidence_zooms_all_faces.jpg` are now committed in `sources/` so `review_r02` has unambiguous proof.
- `LIB17_WEST` (`2017`) carries a warm mobile colour filter; brick and paver colour targets must stay anchored to unfiltered `WILCOX15_NE` (`2015` Nikon D700), while `LIB17_WEST` governs W-face post-2013 geometry, brick knee-wall courses, slot sloped-paver sill, control joints, and coping seams.

---

## Ranked Gap Resolution Summary

1. **G1 (Primary sources & `F12`) — CLOSED:** All 12 source derivatives (`WILCOX15_NE`, live-recovered `LIB17_WEST`, `EA146/150/151/198/203/205/206`, `EA147_149_FOYER`, `HIKS_EES_2026`, `evidence_zooms_all_faces`) verified, saved in `sources/`, and indexed in `reference_index.json`, `viewpoint_log.json`, and `coverage_matrix.md`.
2. **G2 (Recess depths, heads, slots, soldier courses, control joints) — CLOSED:** Measured across all 4 faces (`z_head = 2.48 m`, soldier lintels `z = 2.48..2.68 m`, recess depths `0.73–0.80 m`, sloped berm pavers rising inside the 4 slots from `z ≈ 1.87 m` to `~2.10–2.12 m`, and per-face control joints documented in `README.md` 9.2 and `D3, D4, D6, D18`).
3. **G3 (Brick, paver, and coping material/colour) — CLOSED:** Coping verified as thin `0.06 m` (`z = 4.74..4.80 m`) light grey/mill-aluminum sheet-metal gravel-stop cap with `~3.0 m` lap seams (`LIB17_WEST`, `WILCOX15_NE`, `EA150_S_AERIAL`); wall brick (`RGB 78,66,64`, `CV 0.36`) and variegated buff/orange-brown pavers with dark recessed joints documented (`D11`).
4. **G4 (Modern W & S views; S door/bays) — PARTIALLY CLOSED / S MODERN PHOTO UNOBTAINABLE:** Live `2017` `LIB17_WEST` recovered (`1200x1200`), proving modern W slot, S-end double door, and 4 bays on `0.66 m` brick/soldier knee wall; S recess proven as `2 | central double door + transom | 2` in 4x shadow-lifted `EA150` & `EA198` (`evidence_zooms_all_faces.jpg`). Post-1982 S exterior photo unobtainable on public sources.
5. **G5 (North face direct view, piers, and bays) — CLOSED (1982 direct + 2015 oblique):** Oriented `EA205_N` (`pulibraries/205`) as NNE direct oblique of the North face, cross-checked to `0.005 m` with `WILCOX15_NE` (`2015`) and `EA147_149_FOYER`: 2× `1.42 m` full-depth piers, `3 | 4 | 3` fixed bays on `~0.66 m` brick knee wall, 0 doors, unbroken N lawn, 0 N slots (`D5`).
6. **G6 (2026 masonry project `D9`) — DOCUMENTED TO PUBLIC LIMIT (post-work photo unobtainable):** Located `2026-04-30` & `2026-05-18` Purdue Operations notices (work scheduled through Aug 7, 2026; absent from Nov 2026 active list), but no post-Aug-2026 photo or bid/as-built drawing exists publicly (`D9` remains open).
7. **G7 (Berm crest `D17` & S-west cheek `D1`) — CLOSED:** Outer-wall berm crest calibrated at `9.0 ± 0.5` courses (`0.61 ± 0.04 m`) below the `z = 2.48 m` lintel head on all 4 faces (`z = 1.85 ± 0.10 m`, uniform around building; `1.75–1.87 m` within tolerance) with continuous slope into slots; `D1` resolved via `+0.43 m` LiDAR datum offset plus discrete site object at `(-2.5, -7.6)`.
8. **G8 (Site walks, oval island `D16`, East walk `D12`, State St sunken court `D2`) — CLOSED:** `D12` chronology resolved by `2015-06-03` EXIF; S stadium planting island measured on `0.5 m` orthophoto grid (`x = -3.50..+4.30 m, y = -14.92..-12.48 m`, `±0.15 m`); N overhang ground verified as lawn / narrow gravel-mulch drip edge (not concrete paving); State St sunken court & round stair drum confirmed alive in 2023/2026 at `y ≈ -22.5..-31.0 m` (entirely outside `y = -14.76 m` asset bounds).
