# R204 Chi Psi (`chi_psi`) — Second-Pass Primary Sources

Primary visual, aerial, photogrammetric, and GIS sources for **Chi Psi Fraternity — Alpha Epsilon Tau Lodge** (`950 David Ross Rd, West Lafayette, IN 47906`; Indiana 2018 LiDAR `OBJECTID 409718`; Purdue GIS site cross-reference `FID 748`).

| File | Source / Acquisition | Purpose |
|---|---|---|
| `chipsi_lodge_front_2024_native.jpg` | Native full-res (`574×383`) photo extracted from Chi Psi Summer 2024 Alumni Newsletter PDF p. 3 | Primary frontal facade reference: twin projecting gables, paired arched white lunettes, right-gable white spandrel stacks, left-gable pedimented portico & golden door, gold `Χ Ψ` / `CHI PSI` brick signage, 3-rail concrete stairs, dark espresso-brown hipped roof, warm russet brick, foundation shrubs |
| `chipsi_lodge_front_2024_crop.png` | Cropped captioned page-3 preview of the same 2024 Lodge Opening photo | Caption & address cross-check ("The new Chi Psi Lodge at Purdue University") |
| `chipsi_newsletter_p3_preview.png` | Full page 3 of Chi Psi Summer 2024 Alumni Newsletter | Documentary verification of `Epsilon Tau Lodge: 950 David Ross Rd., West Lafayette, IN 47906` |
| `esri_z20_aerial.png` | Esri World Imagery z20 (`3×3` stitched, leaf-off winter) | High-res roof plan: unified dark-brown hipped main roof, twin NW forward-projecting cross-gables, NW left-gable entry portico & stair pad, SE rear patio pad, 12-vent SE slope row |
| `esri_z20_aerial_gis_overlay.png` | Esri z20 with Indiana 2018 LiDAR `OBJECTID 409718` (yellow `v0..v3`) & Purdue GIS `FID 748` (cyan) | Confirms exact orientation: `v2–v3` (`+Y`, NW) faces the parking lot (front facade — proving R1 was 180° reversed!) |
| `esri_z19_aerial.png` & `esri_z19_aerial_gis_overlay.png` | Esri World Imagery z19 (`3×3` stitched) + GIS overlay | Site context along David Ross Rd, parking lot, wooded SE ravine |
| `google_z20_aerial.png` | Google Satellite z20 (`3×3` stitched, summer 2026) | Crisp roof ridge/hip geometry, 12 evenly spaced SE roof box vents, NE plumbing stacks, SE concrete rear patio & HVAC pad, entry walkway |
| `bing_z19_aerial.png` | Bing Aerial z19 (`3×3` stitched) | Independent third aerial cross-check of hip roof, twin NW gables, and wooded lot context |
| `indiana_lidar_footprints_near_fid748_2026-10-26.json` | Indiana GIO 2018 LiDAR Building Footprints (`OBJECTID 409718`) | Exact structural rectangular shell (`24.869 × 19.014 m`, `472.84 m²`, yaw `+57.740°`) |
| `purdue_gis_FID748_2026-10-27.json` | Purdue ArcGIS `BuildingShapesZip4` (`FID 748`) | Civic address `950 David Ross Rd` & historical `Zeta Psi` / `SOZY` crosswalk |
| `tippecanoe_parcel_at_fid748_2026-10-27.json` | Tippecanoe County Parcel `79-06-13-476-005.000-029` (`OBJECTID 5926645`) | Parcel verification at `950 DAVID ROSS RD` |
| `usgs_epqs_ground_elev.json` | USGS 3DEP 1 m Elevation Point Query (`202.75 m` NAVD88) | Ground elevation reference |
