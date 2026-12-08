STATUS: DONE

Changed:
- audit/knoy_hall/second_pass/sources/ecn_cam67_2020_06_01_overview.jpg: 4K Purdue ECN cam67 overview after MGL demolition exposing Knoy S and W faces
- audit/knoy_hall/second_pass/sources/ecn_cam67_2020_06_01_knoy_south_west_crop.jpg: high-res crop of exposed S, RS4S_e, W3, W_3_4, W_8_9, PH and TW faces
- audit/knoy_hall/second_pass/sources/ecn_cam67_2020_08_04_knoy_sunlit_south_west.jpg: direct-sun 4K crop of Knoy S face and PV array
- audit/knoy_hall/second_pass/sources/ecn_cam67_2019_12_21_pre_demo_mgl_connectors.jpg: pre-demolition view showing 1-storey MGL connectors at v4-v7 and v27-v1
- audit/knoy_hall/second_pass/sources/ecn_cam67_2021_03_17_west_wall_repaired.jpg: post-repair view proving both West bumps demolished and brick wall infilled straight
- audit/knoy_hall/second_pass/sources/ecn_cam68_2020_08_25_knoy_nw_west_oblique.jpg: ECN cam68 oblique from NNW showing Knoy NW/West bar and SW setback
- audit/knoy_hall/second_pass/sources/flickr_69087768_knoy_west_nw_entrance.jpg: close-up of W_8_9 / NW_9_10 entrance, 66-course storey module, and 8-course double-soldier sill apron
- audit/knoy_hall/second_pass/sources/flickr_3609465860_knoy_east_porch_letters.jpg: close-up of ENT cantilevered porch, open v23 corner, 6-bay storefront, flared-serif letters and snow WB reference
- audit/knoy_hall/second_pass/sources/flickr_3608675023_knoy_east_sed_corner_wrap.jpg: close-up of ENT-to-SED re-entrant v22 window wrap and double-soldier apron
- audit/knoy_hall/second_pass/sources/purdue_shorthand_1980s_knoy_east_plaza.jpg: unobstructed 1980s East/SE plaza view confirming coping distribution
- audit/knoy_hall/second_pass/sources/gateway2018_p24_vector_gis_overlay.jpg: PyMuPDF vector CAD overlay (6,253 segments, 0.18-0.22 m residual) on GIS ring v0..v28
- audit/knoy_hall/second_pass/sources/bsa_dudley_highbay_north_windows_knoy_south_proof.jpg: CraneWerks N/S/E/W compass proof identifying bsa_n248/n266 windows as Knoy S face
- audit/knoy_hall/second_pass/sources/polytechnic_knoy_interior_labs_sheet.jpg: 12-panel sheet of Purdue Polytechnic KNOY labs (B038, B028, G001, G007, 106, 114, 155, 206, 228, 238, 346, 374, 376)
- audit/knoy_hall/second_pass/sources/ecn_cam67_cam68_nw_tower_ladder_door_zoom.jpg: 4x dual-webcam zoom triangulating NW tower L5 door (TW_sw_10) and galvanized caged walk-through ladder (TW_13_ne)
- audit/knoy_hall/second_pass/sources/p24_liu_cores_and_labs_calibrated.jpg: 720-DPI calibrated p24 vector plan + upright Liu Fig. 3.19d L1 plan (RMS 0.15 m) resolving 2S02, 2E01, 2E02, ENT vestibule, L1 core walls and L1-L4 labs
- audit/knoy_hall/second_pass/sources/knoy_roof_pv_lidar_ortho_calibrated.jpg: roof-plane-calibrated IndianaMap 2023 ortho + 2018 QL2 LiDAR 3D point overlay + 2017/cam67 PV & solar-thermal verification
- audit/knoy_hall/second_pass/reference_index.json: added 9 new source groups + tower, core/lab and roof PV calibrated sheets; fixed r01 reviewer doc notes
- audit/knoy_hall/second_pass/viewpoint_log.json: added 5 calibrated viewpoints and fixed campus_bldg75 / 1126 entries per review_r01
- audit/knoy_hall/second_pass/coverage_matrix.md: updated all exterior faces and interior spaces to Round 3 evidence
- audit/knoy_hall/second_pass/discrepancy_checklist.md: updated items #5, #10, #11, #13, #15, #16 with Round 3 measurements for r02
- research/second_pass/buildings/knoy_hall/README.md: unified Round 3/3b/3c/3d schedule, LiDAR risers & West step, NW tower ladder/door triangulation (Request 10), roof PV & solar-thermal calibration (Request 13) and snow-calibrated colours
- research/second_pass/buildings/knoy_hall/interior_layout.md: reconciled Stair 2S02, Lift 2E01, NW freight hoistway 2E02, ENT inner vestibule & lobby finishes (Request 11), L1 West-core walls & 11 L1-L4 lab rectangles/fit-outs (Request 12)
- research/second_pass/buildings/knoy_hall/research_report.md: updated after answering Requests 10, 11, 12, and 13

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\req11_12_13\make_req11_12_13_sheets.py` -> roof-plane-calibrated `IndianaMap 2023` (`27.23 px/m`) + `2018 QL2 LiDAR` (`z_roof = 207.55 m` NAVD88 = `18.73 m` local) proving 14x2 PV at `x = -5.00..+8.85, y = -45.15..-42.85 m` (`45 deg` tilt, `z_top = 21.85 m`) and solar-thermal racks at `x = -3.60..+4.40` & `+5.80..+7.30, y = -39.50..-37.70 m` (`~45 deg`, `z_top = 21.15 m`)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\req11_12_13\measure_p24_exact_and_zoom_liu_cerias.py` & `analyze_l1_liu_and_labs.py` -> exact `p24` vector coordinates (`0.20098 m/pt`) and upright `Liu` L1 similarity fit (`8.058 px/m`, RMS `0.15 m`) for `2S02`, `2E01`, `2E02`, `ENT` vestibule, L1 core walls, and L1-L4 labs `106/114/155/206/228/238/304/346/374/376/425`
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\solve_tower_faces.py` -> two-camera ray intersection (`cam67` + `cam68`) locating NW tower galvanized caged walk-through ladder on `TW_13_ne` (`u~3.8 m` from `v13`, `z=18.73..24.52 m`) and tan L5 door on `TW_sw_10` (`u~0.5..1.45 m` NW of `T_sw`)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\verify_lidar_risers_and_ent_z.py` -> verified LiDAR D-face risers (`S1 x=+4.55`, `T32 x=-1.95`, `T43 x=-8.35`), Penthouse bounds (`x -16.80..-1.52, y -3.87..+4.56`), and West 4-storey wall step (`y=4.65-5.0 m`)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\measure_p24_openings.py` -> similarity fit `scale = 0.200980 m/pt (4.9756 pt/m)`, corner residuals `0.180-0.224 m`, `0.914 m` (`3'-0"`) mullion pitch across all faces
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\refs\measure_ent_and_snow_wb.py` -> snow-calibrated sRGB/linear/HSV material swatches (`wb_boxes_flickr3609.jpg` visually checked) and 2x zooms (`zoom_soldier_band_6908.jpg`, `zoom_letters_and_cha_3609.jpg`, `zoom_ent_sed_corner_3608.jpg`, `zoom_sed_1125.jpg`)
- Direct native-pixel pane counts on `3840x2160` ECN `cam67` frames (`native_cam67_west_half.jpg`, `native_cam67_south_half.jpg`, `native_cam67_2021_03_repair.jpg`) cross-checked 1-to-1 with `gateway2018_p24` vector ticks
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building knoy_hall --status` -> verified clean research write-set paths prior to commit

Unverified:
- Close ground-level exterior photos of `NW_13_14` and `NE16/NE18/NE20` (occluded from Northwestern Ave by trees; opening widths/counts are plan-measured to +/-0.22 m from `gateway2018_p24` vector CAD + `Liu` L1 CAD + `KNOY 374/376` interior window photos)
- Exact sub-grade slab elevations of Upper/Lower Basement (`~-4.2 m` / `~-8.5 m` estimated from `KNOY B038` 2-storey high-bay photo; omitted from geometry per brief 1.5 `sp_render` ground constraint)

Skipped (out of scope):
- Asset, builders, renders, `status.json`, `HANDOFF.md` and `change_log.md` (owned by modeler `a13ac93f-37d1-4e5b-b2b7-fd857a1ca218`)

Concerns:
- Discrepancy #15 (`v4-v7` and `v27-v1` 1-storey West bumps): `cam67` proves both bumps were MGL connectors demolished in 2020 and bricked flush by March 2021, but the verified 2018 GIS ring includes `x_min = -22.46 m`. Modeler should keep `KNOY_Footprint_Reference_Wire` / flat ground-level paved pads out to `-22.46 m` (rather than 4.4 m brick volumes) if needed to satisfy `no_footprint_regression` while matching real post-2021 West-wall massing.

---

# Gap Resolution Summary (Round 3, 2026-12-07)

- **Gap 1 (S, W, NW, N schedules) — CLOSED:** Resolved via 4K Purdue ECN `cam67`/`cam68` (2019–2021), Dudley `bsa_n248`/`n266` compass proof, `flickr_69087768`, and `gateway2018_p24` vector CAD calibration (`+/-0.22 m`). Answering Requests 1, 2, 3.
- **Gap 2 (NE stepped ends `NE14..20`, jogs `J15..19`, `SED`) — CLOSED:** `NE14` proven blank brick; `SED` 15–16 panes wrapping `v22`; `NE16/18/20` 6-pane centred strips; `J15` L1 Stair A exit door. Answering Requests 3, 7, 8.
- **Gap 3 (West GIS bumps & service doors) — CLOSED:** Complete 2019 -> 2020 -> 2021 demolition/infill photo sequence + all 5 exterior ground entrance/egress doors located. Answering Request 2.
- **Gap 4 (East `ENT` cantilevered porch, storefront, flared-serif letters, sill apron) — CLOSED:** Resolved via `flickr_3609465860` + `flickr_3608675023` + projective map (`p38`/`featured`). Answering Requests 6, 7, 8.
- **Gap 5 (Rooftop units, `RS4S_e` duct/curbs, L5 access doors, PV) — CLOSED:** Resolved via 4K `cam67` + `cam68` + orthophotos.
- **Gap 6 (Material colours & coping rule) — CLOSED:** Snow-white-balanced sRGB/linear/HSV values + coping rule (pale metal ONLY on L1–L3 East/NE terraces; dark flush cap on L4/R3_strip/PH/Tower) + 8-course double-soldier sill apron. Answering Request 4, 7, 8.
- **Gap 7 & 8 (Interior labs `106..425` & Below-grade `B038` = `pbuildings:4`) — CLOSED:** 15 Purdue Polytechnic KNOY lab pages + `gateway2018_p24` elevator IDs `2E01`/`2E02` + BEP p. 4 shelter list. Answering Request 5.
- **Gap 9 (Viewpoint log) — CLOSED:** Added 5 calibrated camera poses to `viewpoint_log.json`.
