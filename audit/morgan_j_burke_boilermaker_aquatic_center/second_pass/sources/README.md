# Sources — Morgan J. Burke Boilermaker Aquatic Center (`AQUA`) Second Pass

## Primary Geospatial & Imagery Sources
1. **Purdue University ArcGIS BuildingShapesZip4 FeatureServer (Layer 0, FID 895, `BLDG_ABBR = 'AQUA'`):**
   - Official 70-vertex building footprint polygon (`5,254.87 m²`), address (`1226 3rd Street`), occupancy year (`2001`), level metadata (`NUM_LEVELS = 2`, `M = 15.3 ft`, `R = 46.7 ft`).
   - Query endpoint: `https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0`
2. **Esri World Imagery Aerial Orthophoto:**
   - `aqua_aerial_ortho.jpg` — High-resolution top-down leaf-off orthophoto covering `[-86.92385, 40.42750]` to `[-86.92260, 40.42875]`.
   - `aqua_ortho_footprint_overlay.png` — Exact 70-vertex GIS FID 895 footprint plotted onto `aqua_aerial_ortho.jpg`, confirming the 4 stepped flat/high-bay roof volumes, 7 west brick piers, south high-bay diving pavilion, north curved clerestory lobby, and 5 east rooftop 4-fan dehumidification RTUs.
3. **Indiana 2018 Statewide 3DEP LiDAR Index:**
   - Tile `in2018_29951885_12` covering West Lafayette campus (`40.428123° N, 86.923235° W`).
4. **Purdue Athletics & Recreation & Wellness Official Facility Specifications:**
   - Scholer Corporation (2001), 80,521 gross sq ft.
   - Doris Z. Holloway Competition Pool: 8-lane, 50-meter Olympic pool with two Stark movable bulkheads.
   - Diving Well: 17-foot depth, 1m/3m/5m/7.5m/10m platforms, dual 1m & 3m springboards.
   - West-side permanent spectator bleachers (~625 seats) + upper mezzanine viewing gallery, electronic scoreboards, lobby/offices, men's/women's/inclusive locker rooms, hydrotherapy spa.
5. **Untouched Baseline Asset:**
   - `../baseline/baseline.blend` — Exact local-coordinate reference (`placement_origin_xy_m = [-808.683, 80.337]`, `Scene`, `Asset_morgan_j_burke_boilermaker_aquatic_center`).

See full architectural dossier at `research/second_pass/buildings/morgan_j_burke_boilermaker_aquatic_center/README.md`.
