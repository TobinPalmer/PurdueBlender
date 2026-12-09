# Peirce Hall (`peirce_hall`) — Research Report (Second-Pass Research Agent, Brief 1.6 / 1.7 / 1.8)

STATUS: DONE_WITH_CONCERNS

Changed:
- audit/peirce_hall/second_pass/sources/purdue_oep_prce_1st_floor_plan_2026.jpg: official public Purdue OEP 1st-floor architectural CAD plan (`PRCE-1st-floor.png`, `1059x814`, `22.034 px/m` = `4.54 cm/px`, rev. 2026-04-03).
- audit/peirce_hall/second_pass/sources/evidence_oep_1st_floor_registered_to_gis.jpg: GIS-registered local-metre overlay of `OEP-PLAN-2026` proving `0` ground windows on North-East/East/NotchN/WingE, `1` East exit door at `y = +8.70 m`, `3` North Centre-West ground windows (`x = -9.46, -7.83, -6.22 m`), and `MainS`/`NotchN` colinearity at `y = -6.50 m`.
- audit/peirce_hall/second_pass/sources/earchives_2617_2007_sse_aerial_oblique_1600.jpg: downscaled `1600x1002` snapshot of Purdue e-Archives `pbuildings/2617` (Dave Umberger, 2007-10-30 SSE aerial oblique).
- audit/peirce_hall/second_pass/sources/earchives_2617_2618_2007_south_elevations_crop.jpg: dual-view south elevation detail crop sheet (`pbuildings/2617` SSE + `pbuildings/2618` far SSE telephoto) proving `MainS` 3 top windows, `ProjS` off-white cladding + dark bronze/charcoal metal cap flashing, `NotchN` 4+3 top + 3 east tall glazed middle windows, and mottled roof membrane.
- audit/peirce_hall/second_pass/sources/earchives_2621_2616_2007_ene_and_wsw_crops.jpg: opposing 1:1 native crops from `pbuildings/2621` (ENE behind Bell Tower) and `pbuildings/2616` (WSW over University Hall).
- audit/peirce_hall/second_pass/sources/commons_2014_psyc_sign_peirce_nw_1200x1600.jpg: self-contained upright `1200x1600` snapshot of Wikimedia Commons `PS-SIGN` (CC BY-SA 3.0, Mickrine, 2014-04-01) for sparse-checkout independence.
- audit/peirce_hall/second_pass/sources/evidence_mains_notchn_colinear_3way_ortho.jpg: 3-epoch ortho hairline check (`ORTHO-2013`, `ORTHO-2018`, `ORTHO-2023`) confirming `MainS` and `NotchN` colinearity along `y = -6.50..-6.53 m`.
- audit/peirce_hall/second_pass/reference_index.json: corrected `WB-BANNER-2010`/`WB-BLDG1-2002` face tags per `review_r02`, added `OEP-PLAN-2026`, `EARCH-2617`, `EARCH-2618`, `EARCH-2621-2616`, `SANBORN-1951-AND-BOT`, and `r02` review links.
- research/second_pass/buildings/peirce_hall/README.md: updated consolidated construction brief (`D23`–`D27`) while preserving the 2026-10-30 historical checkpoint intact.
- research/second_pass/buildings/peirce_hall/second_pass_findings.md: updated authoritative per-face opening schedule, `MainS`/`NotchN` colinearity (`y = -6.50 m`), `MainS` bay positions (`-16.44, -14.84, -13.23 m`), `ProjS`/`ProjW` dark metal cap flashing & membrane mottling, `BOT` 1966/1980/1989 chronology, and public interior evidence note.
- research/second_pass/buildings/peirce_hall/coverage_matrix.md: upgraded ground-row and south-elevation coverage ratings from `analogy`/`ortho-only` to `CAD plan + photo` and isolated remaining occluded upper bays.
- research/second_pass/buildings/peirce_hall/discrepancy_checklist.md: closed `D1`–`D22` & `D27` against `r02` (`9.50/10`) and added evidence-backed `r03` items `D23`–`D26`.
- research/second_pass/buildings/peirce_hall/viewpoint_log.json: updated camera fits for `P1-ORIG` and `PS-SIGN`, corrected `WB-BANNER-2010` & `WB-BLDG1-2002` headings to West face, and added `EARCH-2617`, `EARCH-2618`, `EARCH-2621`, and `EARCH-2616`.
- research/second_pass/buildings/peirce_hall/source_register.json: recorded URLs, dates, formats, byte sizes, and SHA-256 hashes of all retained sources.
- research/second_pass/buildings/peirce_hall/research_report.md: recorded pass-2 verification, unverified items, scope exclusions, and actionable `r03` concerns.

Verified:
- Visual inspection via `read_file` of all 7 newly committed source snapshots in `audit/peirce_hall/second_pass/sources/` (`purdue_oep_prce_1st_floor_plan_2026.jpg`, `evidence_oep_1st_floor_registered_to_gis.jpg`, `earchives_2617_2007_sse_aerial_oblique_1600.jpg`, `earchives_2617_2618_2007_south_elevations_crop.jpg`, `earchives_2621_2616_2007_ene_and_wsw_crops.jpg`, `commons_2014_psyc_sign_peirce_nw_1200x1600.jpg`, `evidence_mains_notchn_colinear_3way_ortho.jpg`) plus existing `r01`/`r02` comparison sheets (`cmp_scsv_zoom_ne_corner.jpg`, `p1_orig_vs_p1_match.jpg`, `south_vs_ortho4way.jpg`, `winge_vs_2013_east.jpg`).
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\peirce_hall\refs\pass2\measure_cad_openings.py` -> registered `PRCE-1st-floor.png` (`1059x814`) to GIS outer faces (`22.034 px/m` X, `21.994 px/m` Y) and measured core-wall runs across all perimeter walls (`0` windows on `North-East`, `East`, `NotchN`, `WingE`; `1` East door `y = +8.25..+9.16 m`; `3` North Centre-West windows `x = -9.46, -7.83, -6.22 m`; `2` North NW windows `x = -14.64, -13.18 m`; `MainS` & `NotchN` colinear at `px_y = 557` = `y = -6.50 m`).
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\peirce_hall\refs\pass2\fix_2621_and_mains_ruler.py` + `ORTHO-2023` row profile (`py = 524..533`) -> SW wall corner at `px = 135.0` (`x = -19.65 m`) and 3 `MainS` window centers at `px = 214.0, 253.5, 293.5` = `x = -16.44, -14.84, -13.23 m` (`pitch 1.60 m`), matching `EARCH-2618` telephoto fit (`RMS 1.23 px`).
- LiDAR south-edge check on `in2018_29951885_12.peirce_hall_clip.laz` -> `MainS` high-roof south edge `min = -29.926 / p01 = -29.813` vs `NotchN` `min = -29.934 / p01 = -29.653` (confirming colinearity within `0.01–0.16 m`).
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\peirce_hall\refs\pass2\verify_research_pkg.py` -> `JSON OK` (3 files) and `ALL SOURCE FILES, SIZES (<=2.5MB) & SHA256 HASHES VERIFIED OK`.

Unverified:
- North Centre-West middle and top rows (`x ≈ -9.46, -7.83, -6.22 m`) and North NW Bay 3 middle/top (`x ≈ -13.18 m`) — occluded in all public ground and aerial photographs by dense courtyard trees and `PSYC`'s 1-storey west wing; OEP 2nd/3rd-floor plans are not posted on the public BEP page (`purdue.edu/operations/emergency-preparedness/prce/` posts only `PRCE-1st-floor.png`).
- `WingW` (`x = -3.50 m, y = -12.71..-9.00 m` above `z = 3.11 m`) — `3.7 m` re-entrant pocket hidden behind `ProjS` and `CL50` in all public views.
- Close-range (`<5 m`) surface grain/joint profile of `ProjS`/`ProjW` off-white cladding and exact door-leaf panelling of the recessed `East` exit door at `y = +8.70 m` (enclosed service alleys lack public ground close-ups).
- `archives.lib.purdue.edu` HTML finding aid (`agents/corporate_entities/673`, Cloudflare-gated; skipped per brief) and Career-Account-gated Purdue BEP portal PDFs (skipped per brief).

Skipped (out of scope):
- Asset `.blend` / builder edits and Blender rendering (forbidden for research agents per addendum section C).
- Full interior room-layout modeling (`exterior_only` mode per brief 1.6; public interior evidence `OEP-PLAN-2026` and `PRCE-171.jpg` documented for future campus `10/10` pass).
- Uncommitted reviewer scratch files `audit/peirce_hall/second_pass/review_r02/viewpoint_coverage.json` and `window_counts.md` from the earlier paused review session (outside research agent write set).

Concerns:
- **High-impact `r03` exterior corrections (`D23`–`D26`) ready for modeler:** Current `r02` (`9.50/10` in `review_r02`) still contains **25 non-existent ground-floor windows** (`6 North-East + 9 East + 7 NotchN + 3 WingE`) that `OEP-PLAN-2026` and `SC-SV` prove are solid brick walls (plus **1 missing East exit door at `y = +8.70 m`**), a `0.50 m` southward step on `MainS` (`y = -7.00` instead of colinear `-6.50 m`), a `0.47 m` eastward offset on `MainS`'s 3 bays (`-15.97..-12.77` instead of `-16.44..-13.23 m`), and buff limestone instead of **dark bronze/charcoal sheet-metal cap flashing** on `ProjS`/`ProjW`. Applying `D23`–`D26` directly addresses `review_r02`'s remaining `-0.50` exterior deductions.
