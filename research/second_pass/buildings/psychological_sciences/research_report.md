# Psychological Sciences Building (`psychological_sciences`) — Research Report

```
STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/psychological_sciences/interior_layout.md: created complete second-pass interior evidence dossier covering 4 above-grade stories + documented non-modelled basement (`F1 +0.15 m`, `F2 +4.16 m`, `F3 +8.33 m`, `F4 +12.60 m`, `Penthouse +17.00 m`; resolving GIS `FID 239` `26.2/36.7` as Peirce Hall values and fixing `r01`/`r02` `S0..S4` slab clash `D14`), 7 exterior/LiDAR/GIS-locked circulation & core anchors (`PSYC11` North Main Lobby, `PSYC1`-`PSYC5` dual-signed Stem E-W pass-through concourse, Central & East stairwells + elevator core, `NENeck` `y ~ 16.8..18.9 m` corridor line, F2/F3 Peirce fire doors), floor-by-floor room-use zoning (`B110-B182`, `1120-1160`, `1220-1242`, `2102-2197`, `3102-3187`, `4121-4149D`), photo-sampled interior finishes/colours, through-glazing rules, and explicit `[Est]`/`[Gap]` tags
- research/second_pass/buildings/psychological_sciences/README.md: updated item 7 to cross-reference `interior_layout.md` while preserving all exterior dossier content intact
- research/second_pass/buildings/psychological_sciences/coverage_matrix.md: added `## Interior spaces × sources` coverage block (9 interior systems/zones × 7 source groups) and updated exterior summary note for `CAPS-BANNER-2024` / `CAPS-NW-2024`
- research/second_pass/buildings/psychological_sciences/research_report.md: updated Changed / Verified / Unverified / Skipped / Concerns for the 2026-12-09 interior research pass
- audit/psychological_sciences/second_pass/reference_index.json: linked `DEBRIS-2003` local JPEG and added 12 interior & vestibule/through-glazing sources (`OEP-AED-2F`, `CLINIC-70TH-2018`, `CAPS-BANNER-2024`, `CAPS-FRONT-2013`, `CAPS-NW-2024`, `CAPS-HOURS-2022`, `GIS-ADA-ENTRIES`, `CLIN-HB-2022`, `GRAD-HB-2018`, `PSY-SCHED-2019-2021`, `PSY-PRINTERS-2017`, `PSY-DIR-2026`)
- audit/psychological_sciences/second_pass/sources/OEP-2026_psyc_2f_corridor_aed_1600.jpg: downscaled 2026 colour photo of PSYC 2F corridor next to restrooms (`1600x1600`, 292.8 KB)
- audit/psychological_sciences/second_pass/sources/CLINIC-70TH-2018_psyc_1f_corridor_doors.jpg: two native 2018 colour corridor photos of PSYC 1F Clinical wing `1130-1150` (`1059x1600`, 329.8 KB)
- audit/psychological_sciences/second_pass/sources/DEBRIS-2003_psyc_1120_sign_and_corridor.jpg: downscaled 2003 Debris p. 29 interior photos of PSYC Room 1120 signage, brochure rack & corridor doors (`1199x1600`, 250.0 KB)
- audit/psychological_sciences/second_pass/sources/CAPS-BANNER-2024_stem_west_vestibule_passthrough.jpg: Stem West `PSYC1` dual PSYC/Peirce doors & E-W interior vestibule daylight pass-through (`1200x675`, 313.7 KB)
- audit/psychological_sciences/second_pass/sources/CAPS-FRONT-2013_north_entrance_through_glass.jpg: North Main Entrance `PSYC11` through-glass view of inner airlock double doors & warm lobby (`960x257`, 76.7 KB)
- audit/psychological_sciences/second_pass/sources/CAPS-NW-2024_west_wing_leafoff.jpg: leaf-off NW view of 1-storey West Wing N/W slot windows & full-brick SW Bump (`640x360`, 57.6 KB)

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\refs\interior\fix_clinic_and_samples.py` -> extracted native `wb_clinic_70th_2018.pdf` corridor JPEGs, saved 6 permitted source JPEGs (`57.6-329.8 KB` each, `1.32 MB` total, well within the <=12-image / 2-3 MB budget), and computed pixel sRGB/linear samples on `OEP-AED-2F` and `CLINIC-70TH-2018`
- Cross-checked `PSYC` `EVENTS-PSYC-2022` window recess elevations (`F2 4.70..6.42 m`, `F3 8.86..10.60 m`, pitch `4.166 m`) + `LIDAR-2018` roof decks (`4.38, 12.58, 17.00, 20.0 m`) + `PRCE` GIS (`26.1 / 36.6 / 37.0 ft`) -> proved `FID 239` `26.2 / 36.7` are inherited Peirce Hall values and locked non-clashing slab FFLs (`+0.15, +4.16, +8.33, +12.60, +17.00 m`)
- Validated `reference_index.json` and `viewpoint_log.json` JSON syntax and verified on-disk existence + `< 2.5 MB` size of every `local_path` entry

Unverified:
- As-built interior partition & room-by-room floor plans (`G:\GIS\web_pages\html_pages\PSYC.html` and Space Management / 3DCartor require internal Purdue intranet/SSO login; marked `[Gap]`, with corridor/room partitions beyond the 7 exterior/LiDAR/GIS-locked cores marked `[Est]`)
- Exact Floor 1 polarity of `1130-1160` vs `1220-1242` across the two F1 wings beyond `1120` at the North Main Entrance, and direct interior photos inside closed seminar classrooms (`2102, 3102, 3187`), stair flights, and the card-restricted Floor 4 animal research vivarium (`41xx`)
- Shrub/roof-occluded exterior F1 brick slot counts on East Courtyard F1 and lower Stem East, and undigitised physical archive photo folders `UA 62 Box 90` (`1980-1982`) and `MSP 19.004.084` (`1981`)

Skipped (out of scope):
- Editing `.blend` assets, `build_psychological_sciences_second_pass*.py`, `audit/psychological_sciences/second_pass/r02/`, `status.json`, or `HANDOFF.md` (outside research agent write set, addendum section C)
- Below-grade basement 3D geometry specs below `z = 0.00 m` (`sp_render` opaque ground plane constraint, brief 1.5; documented in `interior_layout.md` Section 2)

Concerns:
- Uncommitted builder WIP files exist on disk (`modular/buildings/psychological_sciences.blend`, `audit/psychological_sciences/second_pass/r02/`, `modular/buildings/build_psychological_sciences_second_pass_r02.py`, left untouched per brief). Their kept first-pass interior slabs `PSYC_Interior_Floor_S0..S4` (`z = 0.28, 3.24, 6.20, 9.16, 12.12 m`) cram 5 floors inside the 3-storey height, put `S2` (`6.20 m`) across every F2 window (`D14`), put `S1` (`3.24 m`) inside the 1-storey West Wing, and omit the F4 slab (`12.60 m`); the builder should re-level interior slabs/ceilings and `PSYC1`/`PSYC5`/`PSYC11` vestibules to `interior_layout.md` alongside fixes D14-D20
- Legacy pre-addendum copies of `coverage_matrix.md`, `discrepancy_checklist.md`, and `viewpoint_log.json` exist directly under `audit/psychological_sciences/second_pass/` (outside the addendum section C research write set); canonical updated files live in `research/second_pass/buildings/psychological_sciences/`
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
