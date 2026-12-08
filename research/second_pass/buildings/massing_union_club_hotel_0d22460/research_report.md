STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_union_club_hotel_0d22460/research_report.md: updated gap register after closing G02-G10 and major west/north-wing parts of G01 (answering modeler RESEARCH REQUEST 1-7)
- research/second_pass/buildings/massing_union_club_hotel_0d22460/README.md: appended December 2026 Second-Pass Research Addendum (16-wall GIS plan fit, LiDAR registration, newly recovered Purdue 360 & Flickr sources, complete per-face schedules, materials)
- research/second_pass/buildings/massing_union_club_hotel_0d22460/coverage_matrix.md: canonical face x source coverage matrix
- research/second_pass/buildings/massing_union_club_hotel_0d22460/discrepancy_checklist.md: canonical discrepancy checklist (#1-#13 all resolved)
- research/second_pass/buildings/massing_union_club_hotel_0d22460/viewpoint_log.json: canonical solved camera & panorama viewpoint log
- audit/massing_union_club_hotel_0d22460/second_pass/reference_index.json: added PFL-PATIO-360, FLICKR-52518027190, FLICKR-3667506224, FLICKR-4176911402, FLICKR-143788689, calibrated BoT L02/L04 sheets, and updated solved viewpoints/LiDAR offsets
- audit/massing_union_club_hotel_0d22460/second_pass/coverage_matrix.md: synced with canonical dossier copy
- audit/massing_union_club_hotel_0d22460/second_pass/discrepancy_checklist.md: synced with canonical dossier copy
- audit/massing_union_club_hotel_0d22460/second_pass/viewpoint_log.json: synced with canonical dossier copy
- audit/massing_union_club_hotel_0d22460/second_pass/sources/purdue_vpix2020_patio_overview.jpg: official Purdue 2020 west patio photo
- audit/massing_union_club_hotel_0d22460/second_pass/sources/purdue_vpix2020_patio_north_westface.jpg: 2020 360 cubemap north face (S_body W, blind F1 pair, WBay, StairTower, 1955 North Block W)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/purdue_vpix2020_patio_south_cantedbay.jpg: 2020 360 cubemap south face (S_body W single stack, SouthEnd W 5:1 common bond, 3-storey limestone CantedBay)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/purdue_vpix2020_patio_east_brick_closeup.jpg: 2020 360 cubemap east close-up (1.2 m brick/mortar/limestone + 8Eleven doors)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/purdue_vpix2020_patio_up_screen_eave.jpg: 2020 360 cubemap upward face (2-storey 8Eleven glass curtain wall, F3 cream pair, dentils, eave)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/purdue_vpix2020_patio_west_pmu_context.jpg: 2020 360 cubemap west courtyard context
- audit/massing_union_club_hotel_0d22460/second_pass/sources/flickr_52518027190_2022_grant_st_nw.jpg: post-2020 daylight view (StairTower parallax, 1955 North Block red-orange brick, NCrossBay gable, N_proj)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/flickr_3667506224_2009_garage_elevated.jpg: pre-2020 CC BY-NC-ND 2.0 elevated Grant St Garage view (Porte N slope, E_part 6-pane skylight, S_body E, Tower, Mid E, N court)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/flickr_4176911402_2009_grant_st_leafoff.jpg: pre-2020 leaf-off March view (E_part E/N windows, S_body E F1-F3 notch)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/flickr_143788689_2006_grant_st_winter.jpg: pre-2020 winter leaf-off view
- audit/massing_union_club_hotel_0d22460/second_pass/sources/bot2019_L02_gis_calibrated_south_mid.jpg: 16-wall GIS-calibrated L02 strips (south & middle, RMS 0.216 m)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/bot2019_L02_gis_calibrated_north.jpg: 16-wall GIS-calibrated L02 strips (north W, court, N face, N_cross, N_proj)
- audit/massing_union_club_hotel_0d22460/second_pass/sources/bot2019_L04_roof_and_north_ruled.jpg: L04 roof plan & north wing ruled crop

Verified:
- `16-wall 2D similarity fit` (`solve_exact_req2_3_4_5_6_7.py`) on `L02` (`img_13.jpg`) vs 53-vertex GIS ring -> `S = 18.18623 px/m`, `theta = +0.4980 deg`, `RMS = 0.216 m` (`max = 0.384 m`)
- `LiDAR registration check` (`measure_exact_windows_and_dormers.py`, `master_verification.py`) -> `x_lidar = x_gis + 0.43 m` (`+/-0.08 m`), `y_lidar = y_gis - 0.50 m` (`+/-0.10 m`), open-ground median `h = +0.01..+0.11 m`
- `MARR-EXT-01 ray-trace + FLICKR-52518027190 parallax` (`analyze_req2_4_5_7.py`) -> object behind Tower NE at `u=1215..1285` is `StairTower` east Gothic crown (`x 17.5, y 76.7..82.6, z 20.4..21.5 m`), not a stepped tower section; `NCrossBay` louvred front gable is at `x = 27.94..32.25 m` (centre `29.72 m`), matching `MARR-EXT-01` `u=1605`, `L02`, and `LiDAR` `18.7 m`
- Visually inspected all committed JPEGs and rejected non-UCH candidates (`flickr_4427930558` = PMU west at Academy Park; `flickr_51070192757` = non-UCH building)

Unverified:
- Direct street-level ground photograph of the **1955 North Block north alley/street face (`y = 119.38 m`)** and ground-level view inside the enclosed **PMU service court along `Middle` Block west (`x = 14.16 m`)**: unobtainable from allowed public sources after searching Purdue e-Archives (`pbuildings`, `php/1336`, `debris` 1956, `msa5`, `puhistphot`), Purdue for Life 360 tour, Wikimedia Commons, Flickr, Esri/IndianaMap (`gisdata.in.gov` Imagery folder empty; `gis.tippecanoe.in.gov` HTTP 523/400), and architect/contractor pages (`dmr.bsu.edu` Cloudflare 403, `loc.gov` timeout, `purdueexponent.org` HTTP 429; Street View disallowed). Both faces are constrained to `+/-0.22 m` by `PUR-BOT-2019` (`L01-L05`), `LIDAR-2018`, and leaf-off `ESRI-Z20` oblique lean.
- Exact absence of lettering on the porte-cochere north stone beam (`y = 17.71`) and exact ground-floor door/window sill height on `N_proj` east stair wall (`x = 34.94`, marked `N.I.C.` on `L02-L05`): estimated from architectural symmetry/stair function.

Skipped (out of scope):
- Interior rooms/panoramas in `vpix.net/757664` (`Main Lobby`, `Leaps Coffee`, `Boiler Up Bar`, `8Eleven Bistro`, guest suites): building mode is `exterior_only` (`AGENT_BRIEF.md` 1.6)
- Asset `.blend`, builder scripts, renders, `status.json`, `HANDOFF.md`, `change_log.md` (modeler write set)

Concerns:
- `CantedBay` (`x 3.53..4.71, y 0.41..4.29`), `S_body` W F1 blind brick pair (`y 21.88`), `S_body` W 2-storey `8Eleven` glazed screen (`y 12.51..19.00`), `NCrossBay` position (`x 27.94..32.25` vs `r02` `21.6..26.2`), `NorthBlock` W/N 10-to-12 light schedules + cross gables, `Middle` W 2-vs-3 dormer count, and the `+0.50 m..+0.70 m` `y` shift from `r02` to the true GIS frame are all newly proven by `PFL-PATIO-360`, `ESRI-Z20`, `FLICKR-52518027190`, `LiDAR`, and the 16-wall `L02` fit — sent to modeler `f249dab7` for `r03`.

---

# Ranked Evidence Gap List — Status After Research Pass (`massing_union_club_hotel_0d22460`)

| Rank / ID | Modeler Req | Face or Feature | Resolution Status | Summary of Evidence Delivered |
| --- | --- | --- | --- | --- |
| **G01** | **REQ 1** | West faces (`x 0-15`), north face (`y ~119.4`), north courtyard, and 1955 north block | **PARTIALLY CLOSED (major west & 1955 north-wing coverage recovered; `y=119.4` ground view unobtainable)** | Recovered official post-2020 360 panorama `PFL-PATIO-360` (`6x 1910x1910`) covering `S_body` W, `8Eleven` 2-storey glass wall, `WBay`, `SouthEnd` W, 3-storey limestone `CantedBay`, `StairTower` S/W, and partial `1955 North Block` W; `FLICKR-52518027190` (2022 daylight) + `FLICKR-3667506224` (elevated garage) + leaf-off `ESRI-Z20` cover 1955 North Block W (`5` storeys), `N_cross` S courtyard (`5` storeys), and `N_proj`. Only `y=119.38` street level and `Mid` W lower court lack ground photos (fully scheduled from 16-wall calibrated `L01-L05` + `ESRI-Z20`). |
| **G02** | **REQ 2** | East-face window `y` centres, dormer centres, and `F` / `D` bay extents | **CLOSED** | 16-wall GIS similarity fit (`RMS 0.216 m`) + registered `LiDAR` (`dy = +0.50 m`) + Tower-anchored 7-DOF `CDG` solve reconcile the ~1 m reviewer-vs-modeler split to `+/-0.22 m` (`D_bay 11.31`, `S_body E 15.72, 22.19, 28.26, 34.34`, `F_bay 36.29..40.02` pair `38.99`; `Mid E 50.60, 56.68, 62.72, 68.77`, `MidGableBay 71.89..76.95` pair `74.22`; 8 dormers at `SE/SW 19.0, 31.3` and `ME/MW 53.6, 65.8`). |
| **G03** | **REQ 7** | West, north & courtyard schedules, step-outs, and `L02` glazed screen | **CLOSED** | Confirmed `L01-L02` `8Eleven` glazed screen (`y 12.51..19.00`) is a 2-storey 3-bay dark-framed glass curtain wall inside a flush limestone surround (`PFL-PATIO-360`); found blind brick F1 pair at `y 21.88`, 3-storey limestone `CantedBay`, and exact 12-light/floor W (`y 78.6..115.2`) & 10-light/floor N (`y 119.38`) + cross-gable schedules. |
| **G04** | **REQ 3** | Landmark `Tower` parapet, carved panels, and N & W faces | **CLOSED** | `MidBlock` `12.8 m` mansard abuts Tower N & W up to `12.8 m`, so belfry arched pairs (`10.45..12.93 m`) exist **only on S and E**; above `12.8 m`, `ESRI-Z20` coping + W peak shadow confirm the flat stone-coped parapet (`14.9..15.1 m`) and central peaked shield panel repeat on all 4 faces. |
| **G05** | **REQ 4** | North-block east face, `N_proj`, `NCrossBay` cross gable, and chimneys | **CLOSED** | `LiDAR` + `FLICKR-52518027190` + `MARR-EXT-01` + `ESRI-Z20` confirm continuous `16.3/18.6 m` mansard over `N_proj` with stone-coped east end wall (`x 34.94`); relocated `NCrossBay` from `x 23.9` to **`x = 27.94..32.25 m` (centre `29.72 m`)**, resolving `review_r01`'s unmatched gable; no brick chimneys (only 2 small flat deck curbs). |
| **G06** | **REQ 5** | Alleged "lower stepped section north of the tower" | **CLOSED (refuted & identified)** | Ray-trace on `MARR-EXT-01` + 2-view parallax in `FLICKR-52518027190` + `LiDAR` prove `u=1215..1285` is the `20.4..21.5 m` `StairTower` east Gothic crown (`x 17.5, y 76.7..82.6`) 30 m north (peaked stone coping, vertical stone strips, rectangular louvre), foreshortened behind the front Tower. |
| **G07** | **REQ 6** | Close-up material/colour specs, post-2020 `E_part` skylight, and porte details | **CLOSED** | `PFL-PATIO-360` (`1.2 m` daylight close-up) establishes warm terracotta/red-orange brick (`5:1` common bond with dark headers on 1929 walls; running bond on 2020 piers & 1955 wing), buff-grey ~10 mm mortar, smooth buff Indiana limestone, cream guestroom sash vs dark-bronze storefront frames; post-2020 `ESRI-Z20` + `MARR-EXT-02` confirm `1x6` light-glazed `E_part` skylight (`x ~26.8..28.3, y 19..23`). |
| **G08** | *(Dossier)* | Vertical datums, LiDAR offset, sill heights, `C_link` parapet, notch F1 | **CLOSED** | Quantified `dx = +0.43 m, dy = -0.50 m`, open ground `h ~ 0.05 m`, `C_link` parapet `~9.7 m`, `S_body` W extra string course at `z ~3.55 m`, and leaf-off notch F1 pairs. |
| **G09** | *(Boundary)* | Block A / PMU boundary & `1929 / 1939 / 1953-1955` chronology | **CLOSED** | Cross-checked against `origin/master` PMU dossier (`FID 644`); historic GIS phase ID `292` (`1953-55 PMU Club expansion`) explains Purdue Events' `1929-1953` start-of-construction date vs 1955 completion. |
| **G10** | *(Dossier Sync)* | Canonical dossier files in `research/second_pass/buildings/massing_union_club_hotel_0d22460/` | **CLOSED** | Synced `README.md`, `coverage_matrix.md`, `discrepancy_checklist.md`, `viewpoint_log.json`, and `reference_index.json`. |


## REQ 8–10 Follow-Up Verification Log (2026-12-07)

Resolved modeler geometry & dimension checks (`RESEARCH REQUEST 8`, `9`, and `10`) for `r03`:
- **REQ 8 & REQ 10(c) (`F_bay` & `D_bay` centring):** Confirmed `F_bay` masonry runs `y = 36.29..40.85 m` (into `MidBlock` S, no return at `40.02`), with both its `3.30 m` stone-coped gable (`y = 37.30..40.60`, apex `38.95 m`) and `F1–F3` window pair (`38.95 m`) mutually centred (`MidBlock` S truncates the north `0.63 m` shoulder of the `5.19 m` pavilion). Confirmed `D_bay` upper masonry runs `y = 8.78..13.97 m` (`5.19 m` wide above `E_part` roof, centre `11.37 m`) with both pair (`11.31 m`) and `3.80 m` gable (`9.45..13.25`, apex `11.35 m`) centred.
- **REQ 9(1–6) & REQ 10(a, b, d, e, f):** Documented full photogrammetric, cubemap (`PFL-PATIO-360` 6-DOF + brick-course count), `L01–L05` 4x, and `GIS-aligned LiDAR` schedules in `README.md` §REQ 8–10 (`CantedBay` 4 lights/floor × 3 floors & `15`/`12`-pane sash + spandrel/cornice profile; `8Eleven` 3-bay curtain wall + flush `0.34 m` limestone frame + `0.54 m` brick piers + single F3 pair above + confirmation of **no** 1-storey building wing wall at `y ~ 20.1`; `StairTower` East-only Gothic peak/4 strips/louvre vs flat-coped S/W/N; `NorthBlock` `F1–F5` sills/heads, 4-sided quoin-tabbed limestone surrounds, `13.48 m` continuous F5 sill string course, all **5** step-outs carrying stone-coped cross-gables that die into the flat `18.6 m` mansard deck with no raised N-S ridge across `y = 106..117`, `NCrossBay` bay/gable `27.88..32.22` centred at `30.05` with pair `0.35 m` west at `29.70`, `N_proj` windowless E/N walls + floor-aligned `F1–F5` S-return stack at `x = 33.68`, and `MidBlock` S full `F1–F3` pair).

## REQ 11 Follow-Up Verification Log (2026-12-07)

Resolved `RESEARCH REQUEST 11(a)–(e)` for `r03`:
- **11(a–b) (`CantedBay`):** Verified full GIS SW splay `(3.53, 0.97) -> (4.50, 0.00)` (`1.37 m`), splay clear light width `w = 0.58 ± 0.04 m` (`0.05 m` ashlar reveal), and front pair centred at `y = 2.14 ± 0.05 m` (`lw = 0.65 m`, mullion `0.22 m`) on `y = 0.97..3.31 m`.
- **11(c) (`NorthBlock` N face recessed windows):** Measured true 3 grouped pairs on `L01` (`img_9.png`): `(13.02, 14.73), (18.48, 20.19), (23.89, 25.60) m ± 0.10 m` (first axis east of `N-NW` is `x = 13.02 m`).
- **11(d) (`E_part` roof):** Confirmed `LiDAR` + `MARR-EXT-02` eave `3.85 ± 0.10 m`, west membrane valley `4.00 ± 0.05 m`, and slate ridge `7.15 ± 0.08 m` (`r02` `3.7/3.8/7.2 m` matches).
- **11(e) (`StairTower` machine room):** Refuted `9.0–14.0 × 78.2–81.5` machine-room box via 2D `1 m` LiDAR grid (`20.29–20.49 m` flat interior deck surrounded by `21.25–21.55 m` outer perimeter parapet) + 5x `Esri z20 N`; recommended removal in `r03`.

## Pause & Resume Note (2026-12-08T03:17Z)

- **Paused by coordinator** (`2026-12-08T03:17:33Z`) before executing `RESEARCH REQUEST 12` (`r04` checks).
- **Where to resume:**
  1. Run prepared verification script `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_union_club_hotel_0d22460\refs\solve_req12.py`.
  2. Answer `RESEARCH REQUEST 12`:
     - **(a) Porte-cochere heights:** Mid-span LiDAR `p90/max` (`x_gis 34.5–39.0`) vs W/E gable coping (`33.0–33.7`, `40.0–40.7`) + S/N eaves (`y_gis 11.08, 17.71`) + absolute feature height cross-check (`DD33`, `SHIEL-EXT`, `MARR-EXT-01/02`).
     - **(b) `D_bay` cornice:** Check whether `D_bay` cornice is continuous at `10.20 m` with `S_body` main cornice in `MARR-EXT-02` & `CDG`.
     - **(c) `E_part` ridge & east eave `x`:** Verify east slate eave (`30.0` vs `29.8` behind cornice/gutter) and ridge `x`.
     - **(d) Mansard deck colour & bright roof strips:** Verify deck membrane sRGB in `esri_z20_aerial_clean.jpg` and identify local `(x, y)` and physical features at image pixels `(230, 706)` and `(260, 143)`.
  3. Commit results to `README.md` and `research_report.md` via `git_sync.py --paths` and send `RESEARCH ANSWER 12 <commit>` to modeler `f249dab7-dc22-4cc3-a416-538fe7c9338c`.
