STATUS: IN_PROGRESS

Changed:
- audit/agricultural_and_biological_engineering_abe/second_pass/sources/*.jpg: staged 16 downscaled primary reference snapshots (`S01`–`S13`, each <= 530 KB, long edge <= 1720 px) covering 2023-02-11 3-inch Indiana GIO orthophoto + 76-vertex GIS `FID 406` overlays, 2018-04-20 3DEP QL2 LiDAR elevation & roof sections, Flad/MSKTD/Pepper architectural photography (East, NE, SE, South, West high-bay), Purdue NNE drone oblique & Lyles-Porter elevated South views, 2014 winter North facade site photo, and Purdue e-Archives 1928/1956 historic photos
- audit/agricultural_and_biological_engineering_abe/second_pass/reference_index.json: indexed sources `S01`–`S13` with URLs, providers, license/usage notes, capture dates, SHA-256 checksums, viewpoints, and architectural features
- research/second_pass/buildings/agricultural_and_biological_engineering_abe/research_report.md: initialized checkpoint research report

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_and_biological_engineering_abe\step2_fetch_geo.py"` -> verified 76-vertex CW perimeter (`FID 406`, `3,277.10 m^2`, local XY `[-36.0029, 33.0346] x [-27.5969, 27.2042] m`, `1.80 deg` clockwise axis rotation) and 2023-02-11 `0.0762 m` IGIO orthophoto citation (`OBJECTID 1294854`)
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_and_biological_engineering_abe\step3b_lidar_es_flad_gis.py"` -> verified 2018 3DEP QL2 LiDAR (`59,639` returns): perimeter ground median `188.912 m` NAVD88 (`619.79 ftUS`, flat within `+/-0.15 m`), 1928 North Wing eave `12.20-12.43 m`, main ridge `Z = 16.47 m` at `Y = +19.51 m` (`29.71 deg` N slope `RMSE = 0.042 m`, `27.61 deg` S slope `RMSE = 0.086 m`), and south attic monitor peak `17.06 m`
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_and_biological_engineering_abe\step4c_exact_pixel_math.py"` -> calibrated shift-lens West (`49.121 px/m`) and East (`26.190 px/m`, `RMSE = 1.00 px`) elevations reconciling GIS `Extrution = 58 ft` (`17.68 m`) with 2021 Addition 3-story brick parapet `17.83 m`, F4 clerestory fascia `20.00 m`, and red-tile collar ridge `~23.1 m`

Unverified:
- Direct close-up contemporary ground-level photograph of the 1928+1940 North Wing West end wall (`Edge E01`, `13.604 m`, facing the West service court / Drug Discovery): only the southern bay (`F2` white 1-over-1 sash + tile hip eave) and roof hip (`28.98 deg` in LiDAR) are directly visible in `S09`/`S01`/`S12`; full 2-1-2 symmetry with `Edge E03` (`13.534 m`) is inferred and will be explicitly flagged as estimated in the dossier
- Direct ground-level view inside the narrow `Y = +4.9..+13.6 m` enclosed/semi-enclosed courtyard gap between the 1928 South wall and 2021 Addition North wall below `Z = 6.25 m` (upper floors `F2-F4` are directly verified in `S10` and `S12`)
- Post-2020 airborne LiDAR over the 2020-2021 South Addition (USGS TNM confirms `in2018_29951880_12` is the latest public 3DEP LPC; 2021 Addition heights are photogrammetrically calibrated against CAD-derived GIS widths and LiDAR-measured 1928 wing datums)

Skipped (out of scope):
- Detailed interior floor-plan modeling (`exterior_only` mode per `SESSION_2026-12-08.md` section C; available interior photo/tour evidence will be summarized in `README.md`)

Concerns:
- Baseline asset `modular/buildings/agricultural_and_biological_engineering_abe.blend` extrudes a uniform `18.0 m` flat prism over a simplified 44-vertex ring (erasing the 3-story hipped-roof 1928 North Wing, the 1-story glazed connector, the 4-story+clerestory+tile-collar South Addition, and all `0.609 m` / `0.406 m` GIS structural pier steps), lacks `AssetRoot`, has vertical brick texture stretching, and carries stray brush/image datablock paths.
