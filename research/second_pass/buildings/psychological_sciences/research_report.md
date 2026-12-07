# Psychological Sciences Building (`psychological_sciences`) — Research Report

```
STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/psychological_sciences/research_report.md: initial ranked exterior evidence gap list + Request 1 verification checkpoint
- research/second_pass/buildings/psychological_sciences/README.md: added EVENTS-PSYC-2022 & PEIRCE-P1 (750px) Stem-West/F4 evidence, 3.26 m module, 2.65 m brick split, and updated opening/material schedules
- research/second_pass/buildings/psychological_sciences/coverage_matrix.md: canonical face coverage matrix with 2022 East, Stem-W, F4, and off-nadir S-courtyard entries
- research/second_pass/buildings/psychological_sciences/discrepancy_checklist.md: updated D1-D13 resolving unified 3.26 m precast coffer/window system, 2.65 m brick split, F4 brick cap, and perimeter LiDAR anomalies
- research/second_pass/buildings/psychological_sciences/viewpoint_log.json: added EVENTS-PSYC-2022 and PEIRCE-P1 camera registrations
- audit/psychological_sciences/second_pass/reference_index.json: registered EVENTS-PSYC-2022 and upgraded PEIRCE-P1 (750x499 + Stem-W/F4 left background)
- audit/psychological_sciences/second_pass/sources/EVENTS-PSYC-2022_east_face_750px.jpg: committed 2022 Main-block East face photo
- audit/psychological_sciences/second_pass/sources/PEIRCE-P1_purdue_events_2022_750px.jpg: committed full 750x499 Peirce photo with PSYC Stem-W/F4 at left
- audit/psychological_sciences/second_pass/sources/PEIRCE-P1_left_PSYC_stem_west_crop_x3.jpg: committed 3x zoom crop of PSYC Stem-W & F4 brick mass
- audit/psychological_sciences/second_pass/coverage_matrix.md: synced copy (reason: pre-split path explicitly requested in Modeler Request 1)
- audit/psychological_sciences/second_pass/discrepancy_checklist.md: synced copy (reason: pre-split path explicitly requested in Modeler Request 1)
- audit/psychological_sciences/second_pass/viewpoint_log.json: synced copy (reason: pre-split path explicitly requested in Modeler Request 1)

Verified:
- `EVENTS-PSYC-2022` (`p39874616875585.jpg`, 750x563) verified via 2-D homography (`events_e_solve_fix_Z.json`, RMS 0.42 px, +0.14 m east-grade offset) and brick-course counting (~37 modular courses): Main-block East face (`19.86 m`), F1 brick to `z ~ 2.65 m`, proud precast overhang, **3.26 m (`10 ft 8 in`) center-to-center bay module** (correcting modeler's 1-D foreshortened 2.85 m estimate), 6 narrow dark-bronze-framed windows/row (`~0.68 m` outer sloped-sill recess, `~0.54 m` glass) + 5 wide (`~2.10 m`) blank recessed precast coffers + S partial (`1.35 m`) & N narrow (`0.65 m`) coffers, F2 `4.83-6.56 m`, F3 `8.99-10.72 m`, two-tone vertical precast strips, 1 visible F1 narrow window (`0.48 x 1.28 m`), utility box, and galvanized gooseneck roof ladder
- `PEIRCE-P1` (`p39874616847933.jpg`, 750x499, `px 0..176`) verified by Peirce W-facade ortho geometry + Bell Tower spire collinearity at `px 165`: directly documents PSYC **Stem West face** (`x ~ -13.0`, buff precast 2-row narrow windows + wide blank coffers over ~2.65 m brick F1, overturning `r01` windowless-brick assumption), Main-block West brick face (`y > -6.5`), and red-brown brick F4 W (`x ~ -14`) & S-over-stem (`y ~ -8`, with roof-door hood) walls up to a thin metal coping cap (no precast band on F4)
- Re-inspected `k7_006`, `w001`, `w004`, `k7_005` (12 narrow black windows + 13 grey precast coffers = `43.0 m` at `3.26 m` module), and off-nadir `PSYC-ORT-1` (`south_face_main_block.jpg`): confirms unified 3.26 m narrow-window + blank-recessed-coffer system across N, E, S, and Stem-W faces
- Raw 2018 LiDAR (`psyc_lidar_local.npz` in `req1_verify.json`) verified F4 extents (`x ~ -13.5..28.5, y ~ 0..20.5` + `x ~ -14..-2, y ~ -8.5..0`), Penthouse (`x ~ -8..-2, y ~ -2..7` to `20.4 m`), and Stem width (`x ~ -13..-2`)

Unverified:
- Ground-level photos of Main-block South courtyard, Stem East, NE strip East, and West-wing North faces (Flash helper `beee2dfe` actively hunting external public archives/Flickr/IndianaMap)
- Exact entrance face registration of `PSYC-V1` (reflection of Hovde Hall NNE under geometric check) and Requests 2-7 dedicated answers in progress

Skipped (out of scope):
- Interior layout, stairs, and room research (`mode: exterior_only`, brief 1.6; slab-vs-window alignment noted only insofar as transmissive exterior glazing would expose slabs)
- Asset `.blend`, builder scripts, renders, `status.json`, `HANDOFF.md`, and `change_log.md` (owned by modeler `0873d7ff-89d4-4212-823e-213a9930e5b8`)

Concerns:
- Pre-split `coverage_matrix.md`, `discrepancy_checklist.md`, and `viewpoint_log.json` were placed under `audit/psychological_sciences/second_pass/` rather than `research/second_pass/buildings/psychological_sciences/`; subsequent updates will maintain canonical copies in `research/second_pass/buildings/psychological_sciences/` (and sync if needed with stated reason)
- Low-resolution 1999-2003 North-face photos (`w001`, `k7_006`) were interpreted in `r01` as alternating wide and narrow glass panes, whereas 2022 East-face photo (`fetch10/p39874616875585.jpg`) and 1997 cartoon (`k7_005`) show narrow dark windows alternating with wide blank recessed precast coffers — resolving this cross-face vocabulary is top priority for `r02`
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
