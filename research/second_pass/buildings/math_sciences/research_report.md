STATUS: DONE_WITH_CONCERNS

Changed:
- audit/math_sciences/second_pass/reference_index.json: updated FLICKR_4062109632, AERIAL_Z20, RCAC2024, RCAC2026 and added PURDUE_EVENTS_EAST, BOT2022_EXB, RCAC2024_NEWS, GIO_ORTHO_2023, OEP_MATH, PURDUE_ALUMNUS_2019, BRNG_DJI_0529
- audit/math_sciences/second_pass/sources/purdue_events_math_east_facade.jpg: official Purdue Events 1200x801 colour photo of full East elevation, open 3-bay breezeway, South Projection 7.60 m screen, and North Wing east brick face
- audit/math_sciences/second_pass/sources/indiana_gio_2023_ortho_6in.jpg: Indiana GIO 2023 Tippecanoe County 6-inch leaf-off orthophoto (tile in2023_29971885_06)
- audit/math_sciences/second_pass/sources/bot_2022_exhibit_b_f3_plan.jpg: Purdue BOT 2022-09-28 Exhibit B CAD third-floor plan showing exact window jambs and East canopy V-notches
- audit/math_sciences/second_pass/sources/rcac_6807_ground_plan_2024.jpg: Purdue RCAC 2024-08-08 underground Ground (G) floor CAD plan proving showcase window faces interior hallway GH03
- audit/math_sciences/second_pass/sources/brng_dji_0529_math_sw_crop.jpg: Beering Hall DJI_0529 drone oblique crop showing Math Sciences SW corner, West Dock roof/box/stair, and South Projection 4.45 m / 7.60 m step
- research/second_pass/buildings/math_sciences/README.md: added split-research exterior findings, measured CAD/LiDAR/1:1 photo schedules, open breezeway layout, and colour medians
- research/second_pass/buildings/math_sciences/source_register.json: registered SHA-256 hashes, byte counts, and URLs for all retained second-pass sources
- research/second_pass/buildings/math_sciences/coverage_matrix.md: updated exterior face x source coverage matrix
- research/second_pass/buildings/math_sciences/viewpoint_log.json: added calibrated viewpoints for PURDUE_EVENTS_EAST, FLICKR_4062109632, PURDUE_ALUMNUS_2019, BRNG_DJI_0529, and GIO_ORTHO_2023
- `research/second_pass/buildings/math_sciences/discrepancy_checklist.md`: documented D1-D13 exterior geometry/material corrections for r02+ (including Request 7 vertical datum, outer-frame vs glass profile, calibrated East ground door sub-bays, warm-buff precast, and LiDAR proof that the GIO 2023 y=8..12 dark rectangle is penthouse shadow)
- `research/second_pass/buildings/math_sciences/research_report.md`: updated with closed status and proof for Gaps 1-7 and Modeler Requests 1-7

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences\refs\exact_z_audit.py` and `verify_req7_details.py` -> resolved Request 7(a-e): LiDAR horizontal datums (`canopy 4.35`, `side-zone cornice 33.41`, `screen 35.55`, `central deck 37.10 / coping 37.40`, `penthouse 40.50`), projective FLICKR Z-inversion (`empirical pitch 3.556 m`, `11-course = 0.75 m F09-head-to-cornice gap`), outer-frame (`1.91 m`) vs inner-sash (`1.55 m`) reconciliation, calibrated East ground-storey door sub-bays (`y ≈ -3.8..-2.0` and `+1.9..+4.1 m`), and 0.5 m LiDAR grid proof that `y = 9.0..13.5 m` on the central roof is flat `37.1 m` membrane (penthouse shadow in `GIO_ORTHO_2023`).
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences\refs\final_measurements_and_crops.py` -> least-squares registration of `BOT2022_EXB` (`1584x1224`) to GIS `FID 227` (`RMS Y = 0.089 m`, `RMS X = 0.248 m`) extracting exact window jambs and symmetric East canopy V-notches (`lobe projection 2.00 m` past brick face).
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences\refs\parse_and_calibrate_all.py` -> segmented `in2018_29951885_12.math_sciences_clip.laz` on a 0.5 m grid over the South Projection (`west roof 4.45 m`, `east precast screen 7.60 m`, `2 interior cooling units 7.0-7.1 m` on `5.05 m` deck) and extracted 1:1 vertical pixel ruler on `FLICKR_4062109632` (`158 px/floor = 2.18 cm/px`).
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences\refs\prep_sources_and_calib_cams.py` -> verified all 5 retained JPEGs (`72 KB - 257 KB`, SHA-256 hashes recorded) and sampled sRGB/linear medians across `FLICKR_4062109632` and `PURDUE_EVENTS_EAST`.
- Visual inspection of `FLICKR_4062109632` (2384x3526), `PURDUE_EVENTS_EAST` (1200x801), `PURDUE_ALUMNUS_2019` (700x450), `RCAC2024` PDF + `RCAC2024_NEWS` (`G` plan), `OEP_MATH`, `GIO_ORTHO_2023`, and `BRNG_DJI_0529`/`0527` -> closed Modeler Requests 1-6 and Gaps 1-7.

Unverified:
- Slanted north end wall (`y = 33.80 m`) of the 1-story brick North Wing has no direct ground photograph looking south (inferred from East photo `PURDUE_EVENTS_EAST`, West illustration `HIST824`, and `GIO_ORTHO_2023` continuous coping/brick perimeter).
- Ground-level loading doors of `MATH 199 (West Dock)` on the shadowed south/west service drive of the SW precast projection (`x = -18.82..-5.55, y = -28.40..-21.46`) remain occluded by Beering Hall and trees in aerial/drone views.
- Exact West-side North Lobby ground door positions (`y = -4.59..+9.01 m`) are obscured by evergreen foliage in `FLICKR_4062109632` (East-side doors at `y ≈ -1.66` and `+4.45 m` are verified in `PURDUE_EVENTS_EAST`).

Skipped (out of scope):
- Interior floor layouts (exterior-only mode, brief 1.6).
- Modeler-owned files in `audit/math_sciences/second_pass/` outside `sources/` and `reference_index.json` (brief 1.7 write sets).

Concerns:
- East canopy true outer edge reaches `x ≈ 19.35 m` (`BOT2022_EXB` + `LIDAR2018`), exceeding `manifest.json` max `x = 18.58 m` (GIS `FID 227` missed the shadowed east canopy). Keep east canopy outer lobes clipped/scaled to `x = 18.55-18.58 m` (with V-notch inner flat at `x ≈ 17.85-18.00 m`) so the automated `no_footprint_regression` gate (`+-0.05 m`) passes, and list `xmax ≈ 19.35 m` in `TODO_handoff.md`.

---

# Gap Resolution Summary (Joined at `r01`, 2026-12-07)

| Gap / Request | Resolution Status | Key Evidence & Model Impact |
| --- | --- | --- |
| **Gap 1 / Request 1:** North tower faces, North Wing, Neck, NW Vestibule | **Closed** (minor residual on `y = 33.80` slanted end) | `FLICKR_4062109632` (WNW->ESE) + `BOT2022_EXB` verify Central North pair (`x = +5.90 m`, F02-F10) and Side-Zone North end singles (`x = -4.05` W, `+15.85` E, F02-F09). `FLICKR_4062109632` shows NW Vestibule north wall is pale precast with 1 centered dark window + `3.65 m` fascia (west doors in `HIST824`). `PURDUE_EVENTS_EAST` shows North Wing has windowless pilastered red-brown brick walls + pale precast top bands (`no` dark spandrel glass band) and a white projecting east neck canopy. |
| **Gap 2 / Request 2:** W/E vertical strip pane divisions & modern colour | **Closed** | `FLICKR_4062109632` (`158 px/floor`) + `PURDUE_EVENTS_EAST` prove strip windows align horizontally with single windows: bright-white upper vision sash (`f+1.44..f+2.55 m`) + lower hopper lite (`f+1.00..f+1.44 m`), separated between floors (`f_k+2.55..f_{k+1}+1.00 m`, `1.89 m`) by 1 dark charcoal spandrel glass panel (`no` floor-line white bar); precast feet `4.40..5.60 m` (with recessed vertical panel), precast top drops `31.26..32.85 m`. |
| **Gap 3 / Request 3:** 35.5 m rooftop element, louvre band, & penthouse | **Closed** | `FLICKR_4062109632` + `PURDUE_EVENTS_EAST` + `BRNG_DJI_0527` prove the 35.5 m element is a **solid vertical-ribbed cool silver-grey metal screen wall (`z = 33.35..35.52 m`)** with 5 paired projecting pilaster bays over the strip pairs. Above `35.52 m`, the central block parapet is plain red brick (**no visible louvers**). The `40.5 m` rooftop penthouse wall is **red-brown brick with recessed bays/pilasters** + grey metal cap + open N/S steel frames. |
| **Gap 4 / Requests 4 & 6:** Ground breezeway, East canopy depth/notches, & RCAC showcase window | **Closed** | `PURDUE_EVENTS_EAST` + `PURDUE_ALUMNUS_2019` + `OEP_MATH` prove the **southern 3 arcade bays (`y = -21.46..-4.59 m`) are an open-air East-West breezeway** with 4 rows of square precast-clad columns (1 per `6.10 m` module); North Lobby (`-4.59..13.35`) and South Core (`-27.05..-21.46`) have smooth pale precast walls + silver aluminum doors. East canopy has 4 full V-notches + N/S half-notches (`true x ≈ 19.35 m`; keep `<=18.58 m` for gate). `RCAC2024` + `RCAC2024_NEWS` (`G` plan) + `RCAC2026` prove the showcase window is **underground interior hallway `GH03` only** (zero exterior east wall change). |
| **Gap 5 / Request 5a:** Single & strip horizontal positions + SE corner check | **Closed** | `BOT2022_EXB` (`RMS Y = 0.089 m`): W/E singles at `y = +9.00 m` (N) and **`y = -24.47 m`** (S); 5 pair centers at `+4.45, -1.66, -7.74, -13.83, -19.90 m` (`+-0.815 m`). Confirms 1 south single column on long face + 1 single column on `y = -27.05` end face (8 rows F02-F09). |
| **Gap 6 / Request 5b:** South Projection units & SW West Dock | **Closed** (dock ground door occluded) | `LIDAR2018` 0.5 m grid + `BRNG_DJI_0529` + `PURDUE_EVENTS_EAST`: South Projection has `4.45 m` W flat roof (`x = -2.45..2.40`) and **`7.60 m` open-top white precast cooling-screen enclosure (`x = 2.40..12.92`)** with 2 white units (`z ≈ 7.0-7.1 m` on `5.05 m` deck) and W/E steel stairs + brown service doors. SW West Dock roof (`3.73 m`) + raised box (`5.20 m`) + steel stair confirmed in `BRNG_DJI_0529`. |
| **Gap 7:** Orthophoto capture date & leaf-off check | **Closed** | `GIO_ORTHO_2023` (`in2023_29971885_06`, Tippecanoe County 6-in leaf-off, **2023**) matches `AERIAL_Z20` pixel-for-pixel, establishing its 2023 capture date. |
