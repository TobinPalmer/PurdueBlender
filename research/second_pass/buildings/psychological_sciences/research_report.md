# Psychological Sciences Building (`psychological_sciences`) — Research Report

```
STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/psychological_sciences/README.md: added 2026-12-09 provenance (Walter Scholer & Associates 1978, Kettelhut Construction, 84,878 GSF), single-plane precast/coffer geometry, calibrated PSYC-V1 decal & entrance sizes, w031 1.50 m West-Wing fascia & full-brick SW Bump, 12-corner registered F4/Stem rooftop mechanical schedule, LiDAR metadata, and interior evidence note
- research/second_pass/buildings/psychological_sciences/coverage_matrix.md: updated N entrance, West Wing / SW Bump, Main-block W / NW returns, Stem vestibules, F4 straight N wall, and rooftop mechanical coverage rows
- research/second_pass/buildings/psychological_sciences/discrepancy_checklist.md: added D14-D21 auditing r01 (committed) and r02 (uncommitted WIP renders on disk) against photos, 3-inch ortho, and per-swath 2018 LiDAR
- research/second_pass/buildings/psychological_sciences/viewpoint_log.json: updated w004 camera ([33.2, 28.5, 1.65], heading 248 deg), s7_001/w031 pixel scales, and IND-ORT-2023 12-corner 3D affine fit (RMS 2.48 px = 0.26 m)
- research/second_pass/buildings/psychological_sciences/research_report.md: updated Changed / Verified / Unverified / Skipped / Concerns for 2026-12-09 pass
- audit/psychological_sciences/second_pass/reference_index.json: added BOT-1978, BOT-2012, EARCH-2616, DEBRIS-2003, and annotated source paths
- audit/psychological_sciences/second_pass/sources/IND-ORT-2023_f4_roof_lidar_annot.jpg: 12-corner 3D affine registered F4/Stem ortho with single-return LiDAR h > 17.38 m overlay (192 KB)
- audit/psychological_sciences/second_pass/sources/w031_westwing_swbump_annot.jpg: 4x annotated 1997 masthead showing 1.50 m West-Wing precast fascia, full-brick 5.38 m SW Bump, and brick NW returns (121 KB)
- audit/psychological_sciences/second_pass/sources/PSYC-V1_brick_scale_annot.jpg: brick-course calibrated North entrance west sidelight & lettering diagram (230 KB)

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\refs\pass2_measure_all.py` -> `BOT/3595-3597` (1978-07-24) confirms Walter Scholer and Associates, Inc. (plans 1978-06-12) and Kettelhut Construction, Inc.; `psyc_lidar_local.npz` (`nr==1`) isolates 8 F4 rooftop mechanical clusters and confirms empty F4 NW / Main N apron / Stem N-mid decks
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\refs\pass2_save_annot_sources.py` -> `IND-ORT-2023 12-corner 3D affine fit RMS: 2.48 px (0.262 m)`, saving 3 JPEG diagnostic snapshots (all <= 230 KB)
- `python -c "import json; [json.load(open(p, encoding='utf-8')) for p in ('research/second_pass/buildings/psychological_sciences/viewpoint_log.json', 'audit/psychological_sciences/second_pass/reference_index.json')]; print('JSON_OK')"` -> `JSON_OK` (run after last edit)
- Visual inspection of `r02` renders (`m_events_e.png`, `m_w001.png`, `m_w004.png`, `m_s7001.png`, `c_main_door.png`, `roof.png`) vs `EVENTS-PSYC-2022`, `w001`, `w004`, `w031`, `PSYC-V1`, `EARCH-2613/2617/2621/2622`, and `IND-ORT-2023` confirmed D14 (`S2` slab at `z=6.20 m` visible across F2 windows), D15 (false `4.71 m` shelf and `12.60 m` seam), D16 (`1.50 m` West-Wing fascia & full-brick SW Bump), D17 (5 non-existent roof boxes & `x=5.5` jog in `r02`), D18 (`PSYC-V1` `>=1.60 m` west sidelight & `1.05 m` lettering width), and D19 (black-EPDM vestibules)

Unverified:
- Ground-level F1 brick slot counts occluded by shrubs, mature tree canopy, or neighboring roofs (1-storey West Wing N/W/S faces, East half of South courtyard F1 behind Stanley Coulter, lower Stem East behind Peirce Hall) and exact Stem W/E vestibule door leaf divisions - no unobstructed public street-level photos exist (Commons, Flickr, KartaView, e-Archives checked; Mapillary v4 requires API token)
- Physical archive photo folders `UA 62 Box 90` (folders 10, 15, 27, 1980-1982) and `MSP 19.004.084` (June 1981) - undigitised physical holdings

Skipped (out of scope):
- Interior layout and room modeling (`mode: exterior_only`, brief 1.6; existing public interior evidence noted in `README.md` item 7)
- Editing `.blend` assets, `build_psychological_sciences_second_pass*.py`, `audit/psychological_sciences/second_pass/r02/`, `status.json`, or `HANDOFF.md` (outside research agent write set, addendum section C)

Concerns:
- Uncommitted `r02` leftovers on disk (`modular/buildings/psychological_sciences.blend`, `audit/psychological_sciences/second_pass/r02/`, `modular/buildings/build_psychological_sciences_second_pass_r02.py`) predate Request 11 (`92e40d145`) and contain critical exterior defects D14-D20 (most visibly `PSYC_Interior_Floor_S2` at `z = 6.20 m` slicing across transmissive F2 windows, 5 fictitious roof boxes, and half-height West-Wing fascia / stone-banded SW Bump); the builder should address D14-D20 before submitting `r02`/`r03` for independent review
- Older pre-addendum copies of `coverage_matrix.md`, `discrepancy_checklist.md`, and `viewpoint_log.json` exist directly under `audit/psychological_sciences/second_pass/` (outside the addendum section C research write set); canonical up-to-date files are in `research/second_pass/buildings/psychological_sciences/`
```

---

## Ranked Exterior Evidence Gap List (Joining Split-Research Mode, Brief 1.7)

Baseline context: `r01` (`3e2648a40998...`) scored **6.1 / 10** exterior (`accepted: false`), failing two gates: **`reference_coverage`** and **`no_unresolved_material_discrepancy`**. Modeler `0873d7ff` has also submitted `RESEARCH REQUESTS 1-7` (priority order: `1, 2, 3, 4, 7, 5, 6`), which map directly onto the ranked gaps below.

### Gap 1 — Unreferenced Elevations: Main-Block E, Courtyard S, Stem E/W/S, NE Strip E/S, and West-Wing N
- **Faces / features:** Main-block East (`x = 35.4`, ~259 m²), Main-block South courtyard (`y = -3.3`, ~511 m²), Stem East & vestibule (`x = -3.9..-1.1`, ~239 m²), Stem South / Peirce junction (`y = -24.3`, ~121 m²), Stem West & vestibule (`x = -13..-15.8`, ~239 m², thumbnail-only in `s7_001`), NE strip East/South (`x = 38.86`, `y = 16.53`, ~227 m²), West-wing North on 3rd St (`y = 20.9`, ~120 m²).
- **What is missing or doubtful:** In `r01`, 57% of facade area (~1,477 / 2,597 m²) had no registered photo and 19% (~488 m²) rested only on the 1995 `320x240` `s7_001` thumbnail; all openings on E, S, and Stem E were modelled as unverified North-face estimates, and Stem W upper floors were modelled as low-confidence windowless brick. *(Immediate leads in hand from pre-split `fetch10`: `p39874616875585.jpg` covers Main-block East + NE strip South edge; `p39874616847933.jpg` left background covers Stem West + West upper brick mass.)*
- **Where flagged:** `review_r01/result.json` (`gates.reference_coverage` FAIL; `windows_openings` -1.0; `signature_architecture` -0.5; `proportions_massing_roof` -0.1; `consistency_views` -0.25; Finding 6); `review_r01/viewpoint_coverage.json` lines 18-38, 42-49; `README.md` lines 48, 121-127, 140; `discrepancy_checklist.md` D5, D6; `HANDOFF.md` line 16; Modeler Requests 1, 2, 3, 5.
- **Likely score / gate impact:** **Gate blocker (`reference_coverage`) + ~1.85 to 2.00 pts** across Windows, Signature, Massing, Materials, and Consistency.

### Gap 2 — Upper-Row (F2/F3) Window vs. Recessed-Coffer Vocabulary, Reveal Depth, Mullion/Fin Profile, and Brick-to-Precast Split Height
- **Faces / features:** F2/F3 horizontal bands across Main-block N/E/S and Stem, F1 brick-to-precast height (`z`), and precast spandrel overhang / shadow joint.
- **What is missing or doubtful:** `r01` used shallow (0.15-0.25 m) continuous glass ribbons with thin white mullions separating wide (1.88 m) and narrow (0.58 m) glass panes over a 4.06 m F1 brick base (`±15%` low-res scaling). Reviewer deducted for shallow reveals, missing fin-like piers (`w004`, `w001`), and missing dark shadow line under the proud precast spandrel (`w004`). In addition, `fetch10/p39874616875585.jpg` (2022 E face) shows alternating narrow dark-bronze-framed windows and **wide (~1.8 m) blank recessed precast coffers** with F1 brick rising only to ~2.7 m — requiring verification of whether North-face wide bays (`w001`, `k7_006`, `k7_005`) are likewise shaded recessed precast coffers rather than glass.
- **Where flagged:** `review_r01/result.json` (`gates.no_unresolved_material_discrepancy` FAIL item 3; `windows_openings` -0.25; `materials_colour_depth` -0.30; Findings 4, 5); `README.md` lines 114, 118, 141; `discrepancy_checklist.md` D2, D4, D9; `HANDOFF.md` line 43; Modeler Requests 1, 4.
- **Likely score / gate impact:** **Gate blocker (`no_unresolved_material_discrepancy`) + ~0.55 pts** directly (and governs facade fidelity across every 3-storey elevation).

### Gap 3 — NW Corner Flush Alignment, 4th-Floor Footprint & Coping Band, and Stem East Wall / Vestibule Massing vs. LiDAR
- **Faces / features:** Main-block NW corner (`x = -13.1..-11.4`), 4th-floor animal-facility mass (`z ≈ 17.0 m`) W/E/S/over-stem edges and parapet coping, and 3-storey Stem East wall (`x ≈ -4..-1.1, y = -21..-8`).
- **What is missing or doubtful:** (a) `r01` inset F4 west wall to `x ≈ -11.9` behind a recessed corner pier, contradicting `w001`, `k7_006`, D3, and LiDAR (`17-18 m` at `x = -14..-12`). (b) F4 footprint is ~1 m short on W, E, S, and over-stem edges (95 DSM cells), while 13 cells at `x = 6..13, y = 20..23` remain uncertain (tree canopy vs. projection) and `k7_005` cartoon vs. `w001`/`fetch10` raises F4 cladding/top-band questions. (c) LiDAR reads 13 m along `x = -4..-2, y = -21..-17` where the GIS ring steps out for the east vestibule (`x = -1.1`), requiring raw point-cloud inspection (`laspy`) of the Stem East wall and vestibule overhang/extent.
- **Where flagged:** `review_r01/result.json` (`gates.no_unresolved_material_discrepancy` FAIL items 1-2; `signature_architecture` -0.30; `proportions_massing_roof` -0.30, -0.15; `consistency_views` part of -0.15; Findings 1, 2, 3; `uncertainties` lines 302-303); `review_r01/dsm_compare.json`; `HANDOFF.md` lines 13, 44; Modeler Requests 3, 4, 6.
- **Likely score / gate impact:** **Gate blocker (`no_unresolved_material_discrepancy`) + ~0.75 to 0.85 pts**.

### Gap 4 — Entrances, Vestibules, Peirce Connector, and Face Registration of `PSYC-V1` Door Lettering
- **Faces / features:** North main entrance (`x = -8.0`), NE door (`(32.92, 21.5)`), Stem East & West vestibules (`(-0.55, -17.66)`, `(-15.7, -17.89)`), `PSYC-V1` (2014) door lettering `"Psychological Sciences Building"` with gold slash, and F2-F3 Peirce Hall connection (`y = -24.35`).
- **What is missing or doubtful:** North entrance door count/canopy/reveal is hidden by foliage/cars in `w004`/`k7_006` (`r01` 4-panel storefront vs. `k7_005` triple door); NE door face placement conflicts between OSM re-entrant corner and cartoon north elevation; `PSYC-V1` entrance face is unregistered (reflection analysis pending); Peirce connector/party-wall exterior treatment on F1-F3 (`stem S`) is unverified.
- **Where flagged:** `review_r01/result.json` (`windows_openings` -0.10; `signature_architecture` -0.05 and part of -0.50; Findings 10, 11; `uncertainties` line 304); `README.md` lines 31, 41-42, 49, 118-119, 128, 142; `discrepancy_checklist.md` D8; `HANDOFF.md` line 45; Modeler Requests 3, 4.
- **Likely score / gate impact:** **~0.15 to 0.35 pts** across Windows and Signature.

### Gap 5 — Current Material Colours, Two-Tone Precast Aggregate, Frame Finish, and Glazing Appearance
- **Faces / features:** Red-brown brick, buff/tan precast panel types, window frames/mullions, and exterior glazing.
- **What is missing or doubtful:** Pre-split colour medians came from 1995-2003 `200-526 px` images; reviewer judged `r01` brick too pink/saturated, `r01` glass flat near-black opaque without reflection/variation, and frame finish differed between 1999 North-face interpretation (white mullions) and 2014/2022 photos (dark bronze frames).
- **Where flagged:** `review_r01/result.json` (`materials_colour_depth` -0.15 glass, -0.15 colour/vintage; Finding 7; `uncertainties` line 300); `README.md` lines 44, 54, 132-136, 141; `discrepancy_checklist.md` D10; `change_log.md` line 38; Modeler Request 7.
- **Likely score / gate impact:** **~0.30 pts** in Materials/colour/depth.

### Gap 6 — 1-Storey West Wing, SW Bump Slot Schedule, and North-Side Below-Grade Pit (`D11`)
- **Faces / features:** West wing (`x = -38.86..-12.2, y = -6.67..20.93`, deck 4.4 m), SW bump (deck 4.8 m), and LiDAR `-4.2 m` pit at `(-22, 20)`.
- **What is missing or doubtful:** Only `s7_001` (1995 `320x240` WSW view) shows the west/south wing massing and light precast fascia; all 21 + 4 F1 slot openings are unverified estimates, and the `-4.2 m` LiDAR pit on the north side is unresolved (`open` in `D11`).
- **Where flagged:** `review_r01/result.json` (share of `windows_openings` -1.0, `consistency_views` -0.15; Finding 6); `review_r01/window_counts.json` lines 17-19; `README.md` lines 126-127; `discrepancy_checklist.md` D6, D11; Modeler Request 5.
- **Likely score / gate impact:** **~0.15 to 0.25 pts** (share of coverage and matched-view consistency).

### Gap 7 — Penthouse Position, Rooftop Equipment, East-Stair Fire Chimney (`D12`), Lantern Height, and Perimeter LiDAR Anomalies (`D11`)
- **Faces / features:** Penthouse (`z ≈ 20.0-20.3 m`), rooftop mechanical units, OEP east-stair "fire chimney", North-face bronze lanterns, and perimeter LiDAR returns (`(33.5..39.5, 22..27.5)`, `(0, 23.5)`).
- **What is missing or doubtful:** Penthouse shifted ~1 m west in `r01`; stem exhaust unit modelled 3 m above LiDAR (`16.2` vs `13 m`); `>19 m` unit near `(7, 0)` omitted; no oblique aerial verifies penthouse/equipment cladding or OEP east-stair fire chimney (`open` in `D12`); North-face lanterns mounted ~0.3-0.5 m too low (`w004`); goosenecks/roof ladders (`fetch10` E face) uncatalogued.
- **Where flagged:** `review_r01/result.json` (`proportions_massing_roof` -0.10; `signature_architecture` -0.05; Findings 8, 9); `README.md` lines 43, 51, 130, 142; `discrepancy_checklist.md` D9, D11, D12; Modeler Requests 1, 4, 6.
- **Likely score / gate impact:** **~0.15 pts** (0.10 Roof + 0.05 Lanterns).

### Gap 8 — Uninspected 1980–1982 Purdue Archives Photo Sets and Occupancy Date Conflict
- **Faces / features:** Archival exterior photos (UA 62 Series 3 Box 90 folders 10, 15, 27 [1980-1982]; MSP 19 News Service `19.004.084` [June 1981]) and 1980 vs. 1983 completion date.
- **What is missing or doubtful:** Finding-aid PDFs returned HTTP 403 or pointed to undigitised physical folders in first pass; Purdue Libraries digital collections (`collections.lib.purdue.edu` / `earchives.lib.purdue.edu`) and IndianaMap historical/oblique imagery have not yet been exhaustively queried for digitised surrogates.
- **Where flagged:** `README.md` lines 9, 35, 50, 61-62, 143; `coverage_matrix.md` line 34.
- **Likely score / gate impact:** Indirect enabler for Gaps 1, 4, and 6; if undigitised, will be formally closed as unobtainable physical-only archive holdings.
