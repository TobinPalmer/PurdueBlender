# Jerry S. Rawls Hall (`rawls_hall`) — Second-Pass Exterior Research Dossier

- **Queue rank:** 88 · **Stable ID:** `rawls_hall` · **Second-pass owner:** Rossen · **Scope:** Exterior + Interior (`AGENT.md` 10/10 target)
- **Official name & code:** Jerry S. Rawls Hall (`RAWL`), Purdue Facility `4000-WADM-1388`, Campus GIS `BuildingShapesZip4` `FID 219` (formerly `FID 69`), GlobalID `{CA74C1A9-DD27-4F72-AFDE-F21CC2F67A16}`
- **Address:** 100 S. Grant Street, West Lafayette, IN 47907 (southeast corner of S. Grant Street and Mitch Daniels Boulevard / formerly E. State Street; bounded on the east by Andrew Place)
- **Architects / Engineer / Builder:** Goody, Clancy & Associates (Boston, design co-architect) and Scholer Corporation Architects-Engineers (Lafayette, IN, architect/engineer of record); Fink Roberts & Petrie, Inc. (structural engineer); F.A. Wilhelm Construction Co. (general contractor)
- **Chronology & reference state:** Groundbreaking Spring 2002; completed August 2003; dedicated October 2, 2003 ($35M, ~128,000–132,000 GSF). Target exterior condition is **current completed state (2003–2026)**, which is structurally unchanged on the building shell since 2003 (only adjacent streetscape along Mitch Daniels Blvd was redeveloped in 2017–2018).
- **Supporting files:** [interior_layout.md](interior_layout.md) · [coverage_matrix.md](coverage_matrix.md) · [viewpoint_log.json](viewpoint_log.json) · [discrepancy_checklist.md](discrepancy_checklist.md) · [research_report.md](research_report.md) · [reference_index.json](../../../../audit/rawls_hall/second_pass/reference_index.json) (`30` sources)

---

## 1. Identity, Reference Date, Neighbours, and Ownership Boundaries

1. **Building identity & coordinate frame:**
   - Asset path: `modular/buildings/rawls_hall.blend` · Collection: `Asset_rawls_hall` · Root: `AssetRoot` / `AssetRoot_rawls_hall` at identity.
   - Manifest placement origin (`placement_origin_xy_m`): **`(323.6582336425781, -409.62242126464844)`** in project campus metres (`+X` east, `+Y` north, `+Z` up; geographic origin `40.4274° N, -86.9137° W`).
   - All asset-local coordinates below satisfy: `x_local = x_campus - 323.658`, `y_local = y_campus + 409.622`, `z_local = z_above_grade`.
2. **Neighbouring assets & shared skybridge boundary:**
   - **West across S. Grant St:** **Krannert Building (`krannert_building`, `KRAN`, 403 Mitch Daniels Blvd, rank 45)** stands ~22 m west across S. Grant St (`east wall at campus X ≈ 272.2 m`, `local X ≈ -51.5 m`). Rawls Hall connects to Krannert via a **4th-floor enclosed steel-truss pedestrian skybridge** (`local X = -51.5 to -29.4 m`, `local Y = -4.98 to -0.60 m`, `Z_roof = +20.78 m`) and an underground service/pedestrian tunnel (below grade, excluded). The baseline `rawls_hall.blend` owns the skybridge mesh (`RAWL_Skywalk_*`); preserve skybridge ownership inside `Asset_rawls_hall` and terminate its west portal cleanly at `local X = -51.46 m` (`campus X = 272.20 m`), matching the chamfered concrete support pier near Krannert's east wall (`events_rawls_nw_wide`, `earchives_pbuildings_2752`).
   - **Southwest across S. Grant St:** **Ernest C. Young Hall (`YONG`, 155 S. Grant St)** stands south-southwest of Rawls Hall across the southern surface parking drive (`wm_storm_clouds_young_hall_context`, `earchives_pbuildings_2752`).
   - **East across Andrew Place:** **The Varsity Apartments (101 Andrew Place)** and **Jesse Andrew House (123 Andrew Place)** stand immediately east across Andrew Place (`campus X > 382 m`), outside the Purdue parcel.
   - **2025–2027 Daniels School expansion clarification:** The new Daniels School of Business building (opening Fall 2027) occupies the demolished `KCTR` / Wesley Foundation site **west** of Krannert (`campus X < 210 m`) and does **not** alter Rawls Hall's exterior shell.
3. **Design renderings vs. as-built exterior reconciliation (`frp_scholer_04_preconstruction_render` vs. photos):**
   - Pre-construction renderings (`frp_scholer_04_preconstruction_render`, Fall 2002 *Krannert Magazine* p. 23) depict **three small punched windows** on the southern half of the West Grant St rusticated pier (`V28–V00`) and a foreground reflecting pool.
   - As-built photographs (`goodyclancy_nw_dusk`, `events_rawls_nw_wide`, `wm_rawls_hall_nw_daylight`) prove **those three punched windows and the reflecting pool were never built**: the southern half of `V28–V00` is solid channel-rusticated buff brick above a 16-slat Floor-1 intake louver. Never copy openings from `frp_scholer_04_preconstruction_render`.

---

## 2. Exterior Walkaround & Viewpoint Summary

Twenty-two sources (including **8 distinct real exterior camera positions** across street-level, elevated, close-detail, and distant perspectives, plus 2 interior atrium references, 1 first-floor plan, SSE off-nadir Zoom-20 satellite imagery, and 62,350 classified 3DEP LiDAR points) are logged in [viewpoint_log.json](viewpoint_log.json) and [reference_index.json](../../../../audit/rawls_hall/second_pass/reference_index.json):

| Source ID | Camera Position (Local XY m) | Heading / Height / Dist | Perspective & Coverage | Key Visibility Limits |
| --- | --- | --- | --- | --- |
| `goodyclancy_nw_dusk` (`+ frp_scholer_01`) | `(-48.0, +38.0)` | `132°` / `1.8 m` / `38 m` | Medium NW corner oblique at dusk; full North (`V06–V07`), NE entry (`V10–V15`), NW return (`V01–V06`), NW/West pavilion (`V28–V01`), Skybridge, Curved Vault, interior glow | Far-east `V16–V17` hidden around NE corner; dusk lighting warms interior glass |
| `events_rawls_nw_wide` | `(-52.0, +36.0)` | `135°` / `1.7 m` / `40 m` | Wide-angle NW corner oblique under diffuse overcast daylight; adds Krannert skybridge pier and northern 2 window bays of SW core (`V26–V27`) | Street trees along State St obscure lower E half of `N1–N4` |
| `wm_rawls_hall_nw_daylight` | `(-62.0, +42.0)` | `128°` / `1.7 m` / `50 m` | Geotagged (`40.42411°N, -86.91069°W`) afternoon sunlit oblique; crisp shadow geometry of skybridge, oriel bay, and rusticated channels | Young street trees partially screen `N1–N4` at F1 |
| `wm_happy_hollow_north_state_st` | `(-6.6, +32.5)` | `115°` / `1.6 m` / `18 m` | Geotagged (`40.42407°N, -86.91001°W`) close street view from Mitch Daniels Blvd: close-up of limestone ashlar coursing, window reveals, oriel soffit, and NE recessed bays | CityBus in foreground blocks F1 storefronts of `N2–N7` |
| `events_rawls_memorial_mall_arch` | `(-58.0, +92.0)` | `152°` / `1.4 m` / `95 m` | Distant NNW corridor view through Purdue Gateway Arch showing full 6-bay Grant St Skybridge and curved vault silhouette | Shallow depth of field softens background facade |
| `earchives_pbuildings_1128_nw_sunshades` | `(-28.0, +24.0)` | `215°` / `14.0 m` / `15 m` | Elevated close-up architectural detail (2003-04-24) of NW curtain-wall horizontal aluminum sunshades, steel outrigger beams under curved roof eave, and skybridge pier cap | Tight framing on NW curtain wall and Krannert east face |
| `earchives_pbuildings_2752_south_skybridge` | `(-45.0, -58.0)` | `18°` / `22.0 m` / `58 m` | Elevated SSW view from Young Hall upper floor looking NNE at South face of West block (`V27–V28`), south side of Skybridge X-trusses, and SW clerestory/vault overhang | Crops right of `V27`; does not extend east to `V19–V20` |
| `kmag_fall2003_p07_dedication` | `(-55.0, +22.0)` | `118°` / `1.7 m` / `34 m` | October 2003 WNW street view prior to tree growth, exposing SW core west wall (`V26–V27`) behind Grant St pavilion | Small print reproduction resolution |
| `wm_storm_clouds_young_hall_context` | `(+2.0, -14.0)` | `205°` / `17.5 m` / `0 m` | Geotagged outward view from Rawls 4th-floor south/SE window over south parking toward Young Hall & Krannert | Looks outward; confirms south parking grade and open sightlines |
| `esri_z20_ortho_plain` & `se_south_east_zoom` | Satellite SSE off-nadir | `~345°` (`~13°` off-nadir) | Leaf-off overhead + sunlit SSE elevation of **SE diagonal (`V19–V20`), South core (`V23–V27`), East trellis (`V16–V18`), and entire Roof** | Off-nadir relief displaces `+20.8 m` roof/skybridge ~`4.5–5.5 m` north relative to ground wire; ground-level F1 detail shadowed/trees |
| `lidar_2018_height_map` & `cross_sections` | True orthographic nadir | `NAD83(HARN)` IN West ftUS | **62,350** classified USGS/Indiana 2018 3DEP LiDAR points (`in2018_30001885_12.copc.laz`, `n=8,278` building, `n=6,522` bare-earth perimeter) | Vertical accuracy `±0.08 m`, horizontal point spacing `~0.45–0.65 m`; wall faces have sparse returns |

---

## 3. Footprint, Massing, Roof, and LiDAR Dimensional Constraints

### 3.1 Verified 29-Vertex Ground Footprint (`FID 219` / `RAWL`)
The 29-vertex closed GIS ground polygon has **area `2,286.28 m²`**, **perimeter `243.75 m`**, and **local XY bounds `X = [-29.526, +48.502] m` (`78.03 m` E–W) by `Y = [-24.407, +20.790] m` (`45.20 m` N–S)** (`esri_z20_gis_vertices_overlay`, `roadschool_2024_gis_registration`). Principal structural wall segments (clockwise from West):

| Segment | Local Start `(X, Y)` m | Local End `(X, Y)` m | Length (m) | Outward Normal | Architectural Role |
| --- | --- | --- | ---: | --- | --- |
| `V28 -> V00` | `(-29.357, -3.873)` | `(-29.526, +11.620)` | `15.494` | West (`-X`, `180.6°`) | West S. Grant St Pavilion (`1011` + F4 Skybridge landing + NW curtain wall W return) |
| `V00 -> V01` | `(-29.526, +11.620)` | `(-21.301, +11.710)` | `8.225` | North (`+Y`, `90.6°`) | NW Corner 4-Story + Clerestory Glass Curtain-Wall North Face |
| `V01 -> V06` | `(-21.301, +11.710)` | `(-21.394, +20.193)` | `8.484` | West (`-X`, stepped `0.24 m` pilaster reveal `V02–V05`) | NW Limestone Entrance Return (`"RAWLS HALL"` canopy + 3 stacked picture windows) |
| `V06 -> V07` | `(-21.394, +20.193)` | `(+33.333, +20.790)` | `54.730` | North (`+Y`, `90.6°`) | Primary Mitch Daniels Blvd / State St 4-Story Indiana Limestone Facade (`Bays N1–N9`) |
| `V07 -> V10` | `(+33.333, +20.790)` | `(+33.552, +19.319)` | `1.474` | East (`+X`) | Step-back return into Recessed NE Entry Wing |
| `V10 -> V12` | `(+33.552, +19.319)` | `(+41.116, +19.401)` | `7.564` | North (`+Y`) | Recessed NE Entry Block North Face (`2-bay` F1 colonnade + `2x` 3-lite windows F2–F4) |
| `V12 -> V15` | `(+41.116, +19.401)` | `(+41.096, +14.313)` | `5.088` | East (`+X`) | NE Vestibule East Face (`double doors` to Andrew Pl plaza at F1) |
| `V15 -> V16` | `(+41.096, +14.313)` | `(+48.387, +13.793)` | `7.310` | North (`+Y`, `85.9°`) | East Spur (`1098`) North Wall |
| `V16 -> V17` | `(+48.387, +13.793)` | `(+48.502, +3.225)` | `10.569` | East (`+X`, `0.6°`) | East Spur (`1098`) Andrew Place Elevation + SE Pergola Frame |
| `V17 -> V18` | `(+48.502, +3.225)` | `(+41.176, +3.145)` | `7.326` | South (`-Y`) | East Open Roof Pergola / Trellis South Return (`3 open sky slots` at roof level) |
| `V18 -> V19` | `(+41.176, +3.145)` | `(+43.185, -3.181)` | `6.637` | ENE (`+17.6°`) | East End-Wall of Diagonal Lecture Wing (`RAWL 1086` front/side wall) |
| `V19 -> V20` | `(+43.185, -3.181)` | `(+0.749, -16.670)` | `44.528` | SSE (`-72.4°`, rotated `+17.6°` CCW from E) | Southeast Diagonal Classroom Wing (`1086 / 1062 / 1054`) |
| `V20 -> V22` | `(+0.749, -16.670)` | `(-3.212, -12.919)` | `4.78 + 2.64` | WSW / SSE re-entrant | Re-entrant Pinch Vestibule (`F1 double exit doors` between `1054` and South Core) |
| `V22 -> V23` | `(-3.212, -12.919)` | `(-3.088, -24.302)` | `11.384` | East (`+X`) | South Core East Wall (`restrooms / corridor` facing parking court) |
| `V23 -> V24` | `(-3.088, -24.302)` | `(-12.708, -24.407)` | `9.621` | South (`-Y`) | South Core Windowless Restroom/Mechanical End-Wall |
| `V24 -> V26` | `(-12.708, -24.407)` | `(-16.297, -23.493)` | `0.95 + 3.58` | West step + South (`-Y`) | South Stairwell Bay (`F1 exit door` + `3 stacked horizontal stair windows` F2–F4) |
| `V26 -> V27` | `(-16.297, -23.493)` | `(-16.513, -3.733)` | `19.761` | West (`-X`) | Southwest Core West Elevation (`4 window columns x F1–F4` + SW lobby F1 entry) |
| `V27 -> V28` | `(-16.513, -3.733)` | `(-29.357, -3.873)` | `12.845` | South (`-Y`) | Windowless South Brick Wall of West Pavilion (`1011`, 2 double dark brick bands) |

### 3.2 Measured LiDAR & Story Vertical Elevations (`Indiana 2018 3DEP`, `in2018_30001885_12.copc.laz`)
- **CRS & conversion:** Source point cloud is `NAD83(HARN) / Indiana West (ftUS)` horizontal + `NAVD88 height - Geoid12B (ftUS)` vertical (`1 ftUS = 1200/3937 m = 0.30480061 m`), acquired April 2018.
- **Perimeter bare-earth ground (`Class 2`, `n = 6,522` within 1–14 m outside `RAWL`):** Median **`186.642 m` NAVD88 (`612.34 ftUS`)**, adopted as **`Z = 0.00 m`** local grade datum (`North State St = -0.12 m`, `West Grant St = +0.27 m`, `South/SE = +0.12 m`, `East Andrew Pl = -0.73 m`). **Constraint:** Do **not** build foundation geometry below `Z = 0.00 m` (`sp_render.py` places `SP_Ground` at `min Z`).

| Level / Roof Element | Height `Z` (m) | Basis (`Measured` vs. `Estimated`) | Notes & Constraints |
| --- | ---: | --- | --- |
| **Grade / Floor 1 (`FFL1`)** | **`0.00 m`** | **Measured** (LiDAR `Class 2` median `186.642 m`) | Charcoal granite plinth rises `0.00 to +0.75 m` (`estimated ±0.08 m` from photos). |
| **Floor 2 (`FFL2`)** | **`+5.49 m`** (`18.0 ft`) | **GIS + Photo-calibrated** (`±0.15 m`) | Tall `5.49 m` public ground story; agrees with tall F1 storefronts & NW curtain-wall base (`goodyclancy_nw_dusk`). |
| **Floor 3 (`FFL3`)** | **`+10.58 m`** (`34.7 ft`) | **GIS + Photo-calibrated** (`±0.15 m`) | `5.09 m` (`16.7 ft`) floor-to-floor (`F2 -> F3`). |
| **Floor 4 (`FFL4` & Skybridge deck)** | **`+15.67 m`** (`51.4 ft`) | **GIS + LiDAR-verified** (`±0.12 m`) | `5.09 m` (`16.7 ft`) floor-to-floor; matches Skybridge soffit (`~+15.50 m`) below `+20.78 m` LiDAR skybridge roof! |
| **4-Story Roof Structure (`F05` steel)** | **`+20.33 m`** (`66.7 ft`) | **GIS + LiDAR-backed** (`±0.10 m`) | `4.66 m` (`15.3 ft`) F4-to-steel; `+0.61 m` insulation/deck gives `+20.94 m` finished flat roof. |
| **Skybridge Roof Top** | **`+20.78 m`** | **Measured** (LiDAR `n=280`, `p10–p90: 16.82–20.81 m`, `med 20.78 m`) | Spans `local X = -51.46 to -29.40 m`, **`local Y = -4.98 to -0.60 m`** (`width 4.38 m`, center `-2.79 m`). |
| **Main 4-Story Flat White TPO Roof** | **`+20.94 m`** | **Measured** (LiDAR `n=2,730` across N, E, SE, S wings: `20.91–20.95 m`) | Uniform across North (`+20.94 m`), East `1098` (`+20.95 m`), SE Diagonal (`+20.91 m`), and South Core (`+20.95 m`). |
| **4-Story Limestone Parapet Coping** | **`+21.82 m`** | **Measured** (LiDAR North parapet `med +21.81 m, max +21.85 m`) | `0.88 m` parapet wall above `+20.94 m` flat roof deck (`East max +21.72 m`, `SE max +21.97 m`). |
| **5 North Roof Skylight / Arch Drums** | **`+22.79 m`** | **Measured** (LiDAR `n=35`, `max +22.79 m` + `esri_z20_ortho_plain`) | 5 circular drums (`radius ~1.1 m`, `height ~1.85 m` above deck) at `local Y ≈ +13.9 m`, `local X ≈ -4.2, +1.3, +7.0, +11.6, +17.1 m` (`~5.5 m` grid). |
| **South Core Mech Penthouse** | **`+24.05 / +24.85 m`** | **Measured** (LiDAR `n=115`: deck `+24.05 m`, screen `+24.85 m`) | U-walled rooftop enclosure at `local X = [-13.1, -3.1] m`, `local Y = [-24.4, -17.9] m` (source of GIS `Extrution = 79 ft = 24.08 m`). |
| **Sweeping Curved Standing-Seam Vault** | **`+23.62 to +28.18 m`** | **Measured** (LiDAR `n=1,772` circle fit, **`2.07 cm` median residual**) | Exact cylindrical arc: **Radius `R = 22.160 m`**, center **`(local Y_c = -0.653 m, Z_c = +6.025 m)`**. Spans `local X = -30.12 m` (`0.6 m` W overhang past `V28–V00`) to `local X = +24.44 m` (North half), with a **diagonal SE cutoff** from `(local X = +24.1 m, Y = +2.0 m)` to `(local X = +4.2 m, Y = -6.4 m)` parallel to `V19–V20`. North overhanging eave at `local Y = +12.8 m` (`Z = +23.62 m`); crest at `local Y = -0.65 m` (`Z = +28.18 m`); south edge at `local Y = -6.4 m` (`Z = +27.43 m`). *(Note: GIS `R = 102 ft = 31.09 m` is over-reported by ~2.9 m against 3DEP LiDAR `max +28.26 m`; follow measured LiDAR.)* |

---

## 4. Per-Face & Per-Floor Opening Schedules

All opening dimensions derived from projective pixel ratios against LiDAR-verified `+21.82 m` parapet height and GIS wall lengths are marked **photo-calibrated (`±0.10–0.15 m`)**.

### 4.1 North Principal Elevation (`V06 -> V07`, `L = 54.73 m`, Mitch Daniels Blvd)
- **Reference direction:** **East to West** (`V07` at `local X = +33.33 m` to `V06` at `local X = -21.39 m`), indexed in `annotated_north_nw_schedule` (`goodyclancy_nw_dusk`, `wm_happy_hollow_north_state_st`, `events_rawls_nw_wide`).
- **Structural rhythm (East -> West):**
  1. East corner limestone pier (`~2.2 m`).
  2. **Bays `N1` through `N7` (`7` structural bays at `~5.50 m` / `18 ft` center-to-center, spanning `local X ≈ +31.1 m` down to `-7.4 m`):**
     - **Floor 1 (`Z = +0.35 m` granite sill to `+4.20 m` head, `3.85 m` total height):** Each bay has **1 wide recessed 3-lite storefront window** (`~3.70 m` wide: narrow side lites `~0.75 m` + wide center lite `~2.20 m`, recessed `~0.25 m` into limestone), divided at `Z = +3.35 m` by a horizontal mullion below a **`0.85 m` tall recessed sage-green metal spandrel/lintel panel** (`Z = +3.35..+4.20 m`).
     - **Floors 2, 3, and 4 (`sill/head Z`: F2 `+6.40..+9.35 m`, F3 `+11.50..+14.45 m`, F4 `+16.60..+19.55 m`; each `~2.95 m` tall):** Above each storefront bay sits a **pair of tall punched windows** (`2 windows per bay × 7 bays = 14 windows/floor`). Each window is **`~1.15 m` wide** separated by a **`~0.95 m` limestone mullion pier** (`pair outer span ~3.25 m`), recessed `~0.20 m` into smooth limestone surrounds, with sage-green aluminum frames and a **horizontal upper transom bar** `~0.70 m` below the head (`lower vision pane ~2.25 m`, `upper transom lite ~0.70 m`).
  3. **Bay `N8` (`1` narrow single-window bay at `local X ≈ -10.8 m`, `~3.4 m` W of `N7`):**
     - **Floor 1:** **1 narrow single tall window** (`~1.20 m` wide, `Z = +0.35..+3.35 m` vision glass + `+3.35..+4.20 m` sage-green metal header panel).
     - **Floors 2, 3, 4:** **1 single punched transom window** (`~1.15 m` wide × `2.95 m` tall, identical profile/sill/head to `N1–N7`).
  4. **Bay `N9` (`Projecting 3-Story Oriel Bay Window`, centered at `local X ≈ -15.6 m`, `width ~4.20 m` [`local X = -17.7..-13.5 m`], projecting **`~0.75 m` north** of `V06–V07`):**
     - **Floor 1 (flush in limestone wall beneath projecting F2 oriel soffit):** **1 narrow single tall window** (`~1.25 m` wide, `Z = +0.35..+3.85 m`, recessed in limestone under the cantilevered sage-green soffit at `Z ≈ +5.20 m`).
     - **Floors 2, 3, 4 (`continuous 3-story sage-green aluminum & glass box`, `Z = +5.20 to +20.15 m`):**
       - **North front face (`4.20 m` wide):** **3 vertical glass lites** (`~1.35 m` each) per floor with an upper horizontal transom bar (`~0.70 m` below head) and **2-row paneled sage-green metal spandrel bands** (`~1.25 m` tall) between F2–F3 and F3–F4, plus a projecting sage-green cornice cap (`+20.15 m`) and soffit (`+5.20 m`).
       - **East & West side returns (`0.75 m` deep):** **1 glass lite** (`with matching upper transom + spandrel bands`) on each return per floor!
  5. **West limestone corner pier (`local X = -21.39..-17.70 m`, `~3.7 m` wide):** Solid Indiana limestone ashlar to `V06`.

### 4.2 Recessed Northeast Entry Wing (`V07 -> V16`, State St & Andrew Place)
- **`V10 -> V12` (`7.56 m` North-facing wall, set back `1.47 m` south of `V06–V07`):**
  - **Floor 1:** Open **2-bay limestone colonnade / recessed entry loggia** (`Z = 0.00..+4.20 m`, square corner limestone pier at `V12`), sheltering the recessed NE entrance vestibule (`roadschool_2024_first_floor_plan`, `goodyclancy_nw_dusk`).
  - **Floors 2, 3, 4:** **2 wide 3-lite window bays** (`each ~2.70 m wide × 2.95 m tall` with upper transom bars, separated by a central limestone pier and continuous sage-green spandrel panels between F2–F3 and F3–F4; `wm_happy_hollow_north_state_st`, `goodyclancy_nw_dusk`).
- **`V12 -> V15` (`5.09 m` East-facing vestibule wall):**
  - **Floor 1:** **1 pair of glazed double entrance doors** exiting East into the NE plaza (`roadschool_2024_first_floor_plan`), plus **1 pair of North-facing vestibule double doors** inside the colonnade. Upper floors (`F2–F4`) unphotographed from Andrew Pl (see Section 8 Gap #2).

### 4.3 Northwest Entrance Return (`V01 -> V06`, `8.48 m` West-facing Limestone Return)
- **Reading North to South (`V06 -> V01`, `events_rawls_nw_wide`, `gc_nw_pavilion_and_west_skybridge`):**
  - **Northern pilaster reveal (`V05–V06`, `1.91 m`):** **1 tall narrow Floor-1 slot window** (`~0.95 m` wide, `Z = +0.35..+3.85 m`); solid limestone on `F2–F4`.
  - **Central recessed portal bay (`V02–V05`, `4.42 m` wide):**
    - **Floor 1 (`Z = 0.00..+4.35 m`):** **Double-pair (`4-leaf`) sage-green aluminum glazed entrance doors** (`Z = 0.00..+2.45 m`) with full-width glazed transom (`Z = +2.60..+4.35 m`), sheltered by a **cantilevered flat sage-green metal marquee canopy** (`width ~5.0 m`, projecting **`~2.1 m` west**, fascia `Z = +2.85..+3.35 m`), with incised serif lettering **`RAWLS HALL`** carved directly into the limestone band (`Z = +4.45..+5.10 m`) above!
    - **Floors 2, 3, 4 (`continuous vertical channel`, `Z = +5.35..+19.85 m`):** **3 stacked wide 3-lite picture windows** (`~3.80 m` wide; wider center pane + 2 side panes + upper transom lite on each floor), linked vertically by **paneled sage-green metal spandrels** (`F1–F2`, `F2–F3`, `F3–F4`)!

### 4.4 Northwest Curtain-Wall Pavilion, West S. Grant St Wall, & Skybridge (`V27 -> V28 -> V00 -> V01`)
- **`V00 -> V01` (`8.23 m` North face) + Northern `~8.0 m` of `V28 -> V00` (`local Y = +3.6..+11.6 m`, West face):**
  - **Floor 1 (`Z = 0.00..+5.25 m`):** Solid **channel-rusticated warm buff brick** over `+0.75 m` charcoal granite plinth (`4` recessed horizontal rustication channels spaced `~1.10 m` apart). On the **West face (`V28–V00`, `local Y ≈ +4.2..+6.8 m`)**, a flush **`~2.5 m × 3.2 m` silver horizontal 16-slat mechanical intake louver** sits `0.75 m` above grade (`gc_nw_pavilion_and_west_skybridge`).
  - **Floors 2, 3, 4 (`Z = +5.25..+20.80 m`) + Level-5 Arched Clerestory (`Z = +20.80..+28.00 m`):** Continuous **wrap-around aluminum-and-glass curtain wall**!
    - **Horizontal divisions:** **4 mullion columns (`4 panes`, each `~1.75 m` wide)** on the North face (`eastmost strip ~1.2 m` is solid channel-rusticated buff brick next to `V01`) and **4 mullion columns (`4 panes`, each `~1.95 m` wide)** on the West face.
    - **Vertical divisions per floor (`F2, F3, F4`):** Each `~5.15 m` story has **3 horizontal clear vision lites** (`~1.25 m` tall each) + **1 opaque blue-green spandrel glass band** (`~1.35 m` tall at floor slab). Every horizontal transom carries a **projecting `~0.30 m`-deep anodized silver aluminum sunshade blade** (`earchives_pbuildings_1128_nw_sunshades`)!
    - **Level-5 Clerestory (`Z = +20.80 m` up to curved vault soffit):** Wraps **North** (extending **`~26 m` east** along the roof above `V06–V07` as a glazed north clerestory monitor under the vault eave!), **West** (arched glass gable end with 4 horizontal sunshade fins following the `R = 22.16 m` roof curve), and **South** (`earchives_pbuildings_2752_south_skybridge`).
- **Southern `~7.5 m` of `V28 -> V00` (`local Y = -3.87..+3.60 m`, West face):**
  - **Floors 1–3 (`Z = 0.00..+15.50 m`):** Windowless **channel-rusticated warm buff brick** (`12` horizontal recessed channels from plinth to skybridge).
  - **Floor 4 (`local Y = -4.98..-0.60 m`, `Z = +15.50..+20.78 m`):** **Grant St Skybridge portal** (spans `22.0 m` west to Krannert in **6 equal `~3.65 m` structural bays**, internal diagonal steel X-braces, clear low-E glass `Z = +16.35..+19.95 m`, `0.85 m` sage-grey bottom & top metal fascias, supported at `local X ≈ -47.5 m` by a single `~1.1 m` chamfered/octagonal buff concrete column).
- **`V27 -> V28` (`12.85 m` South face of West Pavilion, `local Y = -3.87 m`):**
  - **Floors 1–4 (`Z = 0.00..+21.80 m`):** **100% windowless** flush warm buff/tan running-bond brick with **two double dark-charcoal glazed brick accent bands** (one pair near `Z ≈ +6.2 m`, one pair near `Z ≈ +18.8 m` with soldier-course vents) and limestone parapet coping (`earchives_pbuildings_2752_south_skybridge`).

### 4.5 Southwest Core, South Wing, Southeast Diagonal Wing, & East Spur (`V26 -> V15`)
- **`V26 -> V27` (`19.76 m` West-facing wall of South Core, `local X = -16.4 m`):**
  - **Floors 2, 3, 4:** **4 paired-window columns** (`~4.4 m` spacing) with sage-green frames/spandrels matching the North facade (`events_rawls_nw_wide`, `kmag_fall2003_p07_dedication`, `esri_z20_se_south_east_zoom`).
  - **Floor 1:** Northern 2–3 bays glazed study/corridor windows + **SW lobby double entrance doors** near southern bay (`roadschool_2024_first_floor_plan`).
- **`V24 -> V26` (`3.58 m` South Stairwell face) & `V23 -> V24` (`9.62 m` South Restroom face):**
  - **`V25 -> V26` (Stairwell):** **Floor 1 double exit doors** (`roadschool_2024_first_floor_plan`) + **3 stacked horizontal stair-landing windows** (`Floors 2, 3, 4`, `~2.2 m` wide; `esri_z20_se_south_east_zoom`).
  - **`V23 -> V24` (Restrooms):** **0 openings** on all 4 floors — solid buff brick (`esri_z20_se_south_east_zoom`, `roadschool_2024_first_floor_plan`).
  - **`V22 -> V23` (`11.38 m` East core wall):** **1 Floor-1 exit door** near southern corner (`V23`) and **1 Floor-1 double exit door** in the `V20–V22` pinch (`roadschool_2024_first_floor_plan`); upper `F2–F4` walls border restrooms/corridor (unseen in shadow; keep windowless along restroom zone).
- **`V19 -> V20` (`44.53 m` Southeast Diagonal Lecture Wing, reading SW -> NE from `V20` to `V19`):**
  - **Cladding:** Flush warm buff/tan masonry with limestone parapet coping (`+21.80 m`) — **NOT a curtain wall** (`esri_z20_se_south_east_zoom`).
  - **4 Paired-Window Columns** spaced across the `44.53 m` run (`centered at ~6.5 m, ~17.5 m, ~27.5 m, and ~38.0 m` from `V20`):
    - **Column SE-1 (`~6.5 m` NE of `V20`, `1054` zone):** **Paired windows on Floors 2, 3, and 4**; **Floor 1 double exit doors** (`roadschool_2024_first_floor_plan`).
    - **Column SE-2 (`~17.5 m` NE of `V20`, `1062` zone):** **Paired windows on Floor 4 ONLY**; solid blank buff masonry on **Floors 1–3** (windowless tiered lecture halls).
    - **Column SE-3 (`~27.5 m` NE of `V20`, `1086` SW zone):** **Paired windows on Floor 4 ONLY**; solid blank buff masonry on **Floors 1–3**.
    - **Column SE-4 (`~38.0 m` NE of `V20`, `1086` NE zone):** **Paired windows on Floors 2, 3, and 4** (plus possible F1 shaded classroom window at `1086`, consistent with motorized shades in `RAWL_1086_Class_Guide_2023.pdf`).
- **`V15 -> V19` (`East Spur 1098` & `Open Roof Pergola V16–V18`):**
  - **`V16–V17–V18` southern half (`~7.3 m × 4.5 m`):** Forms an **open architectural frame / terrace bay** topped at `+20.95 m` by a **limestone/precast pergola slab pierced by 3 parallel E–W rectangular sky slots** (`esri_z20_se_south_east_zoom`). Ground-level/street photos of `V16–V17` from Andrew Place are unavailable (Section 8 Gap #1).


---

## 5. Signature Architectural Details, Profiles, and Depth

Every element below creates strong oblique parallax or shadow lines and **must be modeled in 3D geometry** rather than flat textures:

1. **Sweeping Curved Standing-Seam Vault & Tapered Steel Outriggers (`goodyclancy_nw_dusk`, `earchives_pbuildings_1128_nw_sunshades`, `earchives_pbuildings_2752_south_skybridge`, `lidar_2018_cross_sections`):**
   - **Cylindrical shell:** Extruded along `X` (`local X = -30.12 to +24.44 m`, with the diagonal SE miter from `(+24.1, +2.0)` to `(+4.2, -6.4)`) using circular arc **`R = 22.160 m`**, center `(local Y = -0.653 m, Z = +6.025 m)`, slab/fascia thickness **`~0.35 m`**.
   - **Overhangs:** Cantilevers **`~1.4 m` north** past the north clerestory glass (`to local Y ≈ +12.8 m`), **`~0.60 m` west** past the Grant St curtain wall (`to local X ≈ -30.12 m`), and **`~0.80 m` south** past the south clerestory glass.
   - **Exposed underside structure:** Dark charcoal-grey painted **tapered steel I-beam outriggers** spaced every `~3.8–4.0 m` (`aligned with curtain-wall vertical mullions`) project beneath the silver standing-seam metal deck and perimeter bullnose gutter/fascia (`earchives_pbuildings_1128_nw_sunshades`).
2. **NW Curtain-Wall Horizontal Anodized Aluminum Sunshades (`earchives_pbuildings_1128_nw_sunshades`, `gc_nw_pavilion_and_west_skybridge`):**
   - Continuous extruded silver aluminum airfoil/flat sunshade blades (**projection `~0.30 m`**, thickness `~0.05 m`) mounted along **every horizontal transom mullion** across both the North (`V00–V01`) and West (`V28–V00` north half) curtain-wall faces (`4 blades per floor on F2, F3, F4` + `4 blades on F5 clerestory` = **16 horizontal sunshade tiers**).
3. **3-Story Projecting Sage-Green Oriel Bay Window (`Bay N9`, `goodyclancy_nw_dusk`, `wm_happy_hollow_north_state_st`):**
   - Projects **`~0.75 m` north** (`local Y = +20.2 to +20.95 m`), `~4.20 m` wide (`local X = -17.7 to -13.5 m`), `Z = +5.20 to +20.15 m`.
   - Moulded horizontal sage-green metal cornice cap (`+0.12 m` proud of bay face), recessed 2-panel horizontal metal spandrels between floors, and flush dark-grey metal soffit at `Z = +5.20 m`.
4. **NW `"RAWLS HALL"` Cantilevered Canopy & Carved Limestone Header (`V02–V05`, `events_rawls_nw_wide`):**
   - Flat horizontal sage-green metal marquee (`~5.0 m` wide × `2.1 m` west projection, `0.50 m` fascia height at `Z = +2.85..+3.35 m`) cantilevered from the `0.24 m`-recessed portal bay, with incised serif **`RAWLS HALL`** lettering (`~0.28 m` cap height) centered in the smooth limestone frieze (`Z ≈ +4.75 m`) above the transom.
5. **Channel-Rusticated Masonry Reveals (`V28–V00` & `V00–V01` east pier, `gc_nw_pavilion_and_west_skybridge`):**
   - Horizontal recessed rustication channels (`~0.08 m` tall × `~0.05 m` deep, dark shadow line) cut every **`~1.15–1.25 m` vertically** from `+0.75 m` plinth to `+20.80 m` parapet, aligning directly with the horizontal curtain-wall mullions!
6. **Grant St Skybridge X-Truss & Chamfered Concrete Pier (`events_rawls_nw_wide`, `earchives_pbuildings_2752_south_skybridge`):**
   - **6 structural bays** across `22.0 m` span; visible interior **diagonal steel X-bracing** (`dark grey/charcoal wide-flange steel diagonals + verticals`) behind clear glass (`Z = +16.35..+19.95 m`), framed by `0.85 m` tall paneled sage-grey metal fascias top and bottom.
   - **West support pier (`local X ≈ -47.5 m, local Y = -2.79 m`):** Single **octagonal/chamfered pale-buff concrete column** (`~1.05 m` diameter, `Z = 0.00..+15.0 m`) topped by a flared rectangular concrete hammerhead capital (`~1.8 m × 0.50 m`) and twin steel bearing pads (`earchives_pbuildings_1128_nw_sunshades`, `earchives_pbuildings_2752_south_skybridge`).
7. **East 4-Story Open Pergola / Trellis Frame (`V16–V17–V18`, `esri_z20_se_south_east_zoom`):**
   - At the SE corner of the East spur (`local X = +41.2..+48.5 m, Y = +3.1..+7.5 m`), the full-height masonry frame carries a `+20.95 m` roof beam grid pierced by **3 parallel E–W open rectangular trellis slots** (`each ~4.5 m × 0.9 m`).

---

## 6. Facade-Specific Material and Color Map

All sRGB values below are **uncalibrated photographic median samples** from `material_color_swatches` across sunlit (`wm_rawls_hall_nw_daylight`), overcast (`events_rawls_nw_wide`), and shaded (`earchives_pbuildings_2752`, `wm_happy_hollow_north_state_st`) views — never calibrated reflectance measurements:

| Material Zone | Exterior Distribution | Surface Pattern & Scale | Photo sRGB Samples (Sunlit / Overcast / Shade) | Recommended Procedural PBR Guidance |
| --- | --- | --- | --- | --- |
| **Indiana Bedford Limestone Ashlar** | Entire **North facade (`V06–V07`)**, **NE recessed entry (`V07–V15`)**, **NW entrance return (`V01–V06`)**, and **parapet copings** on all 4-story walls | Cut stone blocks (`~0.60–1.20 m` courses × `1.2–1.8 m` lengths) with subtle alternating smooth/honed vs. faintly warmer buff courses (`wm_happy_hollow_north_state_st`) | Sunlit `#dbd1c3` `(219,209,195)` · Overcast `#d8cac3` `(216,202,195)` · Shade `#736e69` `(115,110,105)` | Warm cream-buff stone (`linear ~0.58, 0.52, 0.45`), roughness `0.68`, fine stone grain + subtle per-course tonal variation (`±4%`) and `8 mm` mortar joints |
| **Channel-Rusticated Warm Buff Brick** | **West Grant St Pavilion (`V28–V00`)** and **NW Curtain-Wall East Pier (`V00–V01`)** | Modular running-bond buff/tan brick interrupted every `~1.20 m` vertically by `80 mm`-high × `50 mm`-deep horizontal recessed shadow channels | Sunlit `#cfc2ae` `(207,194,174)` · Overcast `#c7ac9a` `(199,172,154)` |Slightly warmer/more golden-tan than the limestone (`linear ~0.50, 0.41, 0.32`), roughness `0.78`, standard brick course bump (`~68 mm` course height) + modeled horizontal channels |
| **Flush Warm Buff Brick + Dark Glazed Bands** | **South face of West Block (`V27–V28`)**, **SW/South Core (`V22–V27`)**, **SE Diagonal Wing (`V19–V20`)**, and **East Spur (`V15–V19`)** | Running-bond warm buff/tan brick with **two double courses of dark charcoal-brown glazed brick** (`Z ≈ +6.2 m` and `Z ≈ +18.8 m`; `earchives_pbuildings_2752`) | Shade `#68666d` `(104,102,109)` (matches overcast buff brick `#c7ac9a` in diffuse light); dark bands `#2c282a` | Same warm buff/tan brick base as West pavilion (`zero red brick!`) + dark charcoal-brown glazed accent courses (`roughness 0.35`) |
| **Charcoal / Warm-Grey Granite Plinth** | Continuous `~0.75 m` (`0.00..+0.75 m`) water-table base along all street & plaza perimeters | Large honed dark warm-grey/taupe granite slabs (`~1.5 m` joint spacing) | Overcast `#7a6862` `(122,104,98)` | Dark warm charcoal-taupe granite, roughness `0.48`, subtle speckle |
| **Sage / Celadon-Green Painted Aluminum** | Punched window frames, F1 storefront mullions/headers, **3-story Oriel Bay (`N9`)**, **NW marquee canopy**, and **NW Return spandrels** | Smooth fluoropolymer (Kynar) painted architectural aluminum with recessed panel joints | Overcast `#9da39f` `(157,163,159)` · Deep shade `#334143` `(51,65,67)` · Skybridge `#3b4747` | Muted celadon/sage grey-green (`sRGB ~125, 142, 138`), metallic `0.35`, roughness `0.42` |
| **Anodized Silver Metal & Standing-Seam Roof** | **Curved Vault Roof + Fascia**, **NW Curtain-Wall Sunshade Blades**, and **F1 West 16-Slat Intake Louver** | Standing-seam ribs every `~0.45 m` along `X` on vault; clear-anodized extruded aluminum on sunshades/louver | Daylight `#87837d`..`#b8bec4` | Brushed/anodized silver-grey metal (`metallic 0.80`, `roughness 0.32`) |
| **Architectural Low-E Vision & Spandrel Glass** | All windows, NW curtain wall, F5 clerestory, and Skybridge | Clear neutral green-grey low-E double glazing (`vision`); darker blue-green opaque back-painted glass (`curtain-wall spandrels`, `#455d5a`) | Spandrel `#455d5a` `(69,93,90)` | Vision glass: slight cool green-blue tint, `IOR 1.52`, moderate transmission (`~0.65–0.75`) + faint reflectivity so interior slabs/rooms read cleanly without black voids |
| **White TPO Flat Roof Membrane** | All `+20.94 m` 4-story flat roof decks (`North, East, SE, South`) | Bright white reflective single-ply membrane (`esri_z20_ortho_plain`) | Aerial `#e6e8e6` | Off-white matte membrane (`roughness 0.85`) |

---

## 7. Evidence-Led Construction Brief & Interior Presence Note

### 7.1 Step-by-Step Builder Priorities (`build_rawls_hall_second_pass.py`)
1. **Fix ground datum first (`Gate / Plinth Fix`):** Remove or clamp `RAWL_Basement_Foundation_Walls` and `RAWL_FloorSlab_Basement` so **no vertex in `Asset_rawls_hall` sits below `Z = 0.00 m`**. Preserve `AssetRoot` at identity and exact 29-vertex `RAWL_PTS` footprint (`no_footprint_regression`).
2. **Rebuild 4-story shell & correct floor levels:** Set perimeter masonry top to **`Z_roof_deck = +20.94 m`** and coping top to **`Z_parapet = +21.82 m`**. Place interior floor slabs at **`FFL1 = 0.00 m`, `FFL2 = +5.49 m`, `FFL3 = +10.58 m`, `FFL4 = +15.67 m`**, and roof ceiling/deck at **`+20.33..+20.94 m`** (eliminating the false 5th window row and ensuring zero slabs cut across vision glass).
3. **Separate primary Limestone vs. secondary Buff Brick masses:** Assign Indiana Limestone ashlar to `V01–V15` (`NW Return`, `North Main`, `NE Recessed`), channel-rusticated buff brick to `V28–V01` (`West Pavilion` & `NW E-pier`), and flush buff brick with double dark-glazed bands to `V15–V28` (`East, SE Diagonal, South, SW`).
4. **Construct the signature NW Pavilion, Curved Vault, & 5 Roof Drums:** Build the `V28–V00–V01` (`F2–F5`) curtain wall with `16` tiers of `0.30 m` silver sunshade blades, the `R = 22.160 m` cylindrical standing-seam roof vault (`local X = -30.12..+24.44 m` with SE diagonal miter and tapered steel outriggers), the 5 north roof drums (`+22.79 m`), and the South Core mechanical screen (`+24.05/+24.85 m`).
5. **Relocate & detail the Level-4 Skybridge:** Move to **`local Y = [-4.98, -0.60] m`**, **`Z = +15.50..+20.78 m`**, 6 glazed bays, interior steel X-trusses, and the chamfered concrete column at `local X = -47.5 m`.
6. **Apply exact per-face opening schedules (Section 4):** North `N1–N9` (including the 3-story projecting sage-green Oriel Bay `N9`), NE 2-bay colonnade + 3-lite windows, NW `"RAWLS HALL"` canopy + 3 picture windows, West F1 16-slat louver, windowless `V27–V28` & `V23–V24`, SW `V26–V27` 4-bay grid, South stair `V25–V26` 3-floor stack, SE diagonal `V19–V20` **4 paired-window groups** (`F2–F4` at ends, `F4`-only in middle 2 bays), and East `V16–V18` 3-slot open roof trellis.

### 7.2 Full Second-Pass Interior Dossier (`AGENT.md` Exterior + Interior 10/10 Scope)
- **Complete interior dossier:** See **[interior_layout.md](interior_layout.md)** (`2026-12-09`) for the full 4-story + clerestory vertical slab/ceiling schedule, below-grade `B = -5.49 m` exclusion (`sp_render` ground constraint), 4-story East-to-West cascading Central Atrium (`FFL1 -> FFL2 -> FFL3` with sweeping curved North balconies `F2–F4`, cylindrical buff/slate columns, cherry-wood `F2->F3` stair, and 2 `F4` bridges), **2.5-story vaulted 3rd-Floor Commons (`RAWL 3011`)** behind the `F3–F5` NW curtain wall (`FFL4` stepped back as a mezzanine!), verified 17-room classroom/conference schedule (`RAWL 1011..4082` + `Suites 2020/21 & 3029` + `25` breakout rooms), procedural finishes/lighting, through-glazing visibility rules, and the 6 baseline interior discrepancies in `rawls_hall.blend` (`19d2ec5828da`).

---

## 8. Explicit Gap and Conflict Register

| # | Affected Face / Feature | Why Current Evidence Is Incomplete | Sources & Approaches Already Tried | What Would Resolve It | Impact on Exterior Model |
| --- | --- | --- | --- | --- | --- |
| **1** | **East Spur (`V15–V17`, `10.57 m` Andrew Place wall) F1–F4 fenestration** | Facing narrow residential Andrew Place; occluded in all State St / Grant St photos and tangential to SSE satellite view. Only its `+20.95 m` roof, `+21.72 m` parapet, and southern 3-slot open roof pergola (`V17–V18`) are directly visible. | Queried Purdue e-Archives (`pbuildings`, `kmag`), Wikimedia Commons `400 m` geosearch (`Jesse Andrew House`, `The Varsity`, 30 `Purdue State Bank` EXIF headings), Goody Clancy, FRP/Scholer, Purdue Events, and Road School 2024 plan (`shows room 1098 + stair with no E exterior door`). | Ground-level photograph looking west from `101–115 Andrew Place` or official Scholer East Elevation sheet. | **Low–Moderate** (`10.57 m` secondary rear spur); preserve solid stair wall on north half and modest buff-brick/limestone frame consistent with `1098` & the verified `V17–V18` 3-slot pergola without inventing dense glazing. |
| **2** | **SE Diagonal Wing (`V19–V20`) & South Core (`V22–V26`) ground-level (`F1`) close detail** | SSE off-nadir Zoom-20 imagery (`esri_z20_se_south_east_zoom`) clearly resolves upper-floor (`F2–F4`) window bays and blank lecture walls, and `roadschool_2024_first_floor_plan` locates every F1 exit doorway, but shadow/trees obscure exact F1 door frame/canopy trim and brick accent-band heights along `V19–V26`. | Checked `wm_storm_clouds_young_hall_context` (looks outward from Rawls), `hawkins_grid` (trees block Rawls base), `RAWL_1086_Class_Guide_2023.pdf` (embedded JPEGs extracted), Purdue OEP, and Flickr/web searches. | Ground-level walkaround photo from the Rawls/Young Hall south surface parking lot. | **Low**: F1 door positions (`1054` SE exit, `V20–V22` pinch exit, `V25–V26` stair exit, `V22` E exit) are plan-backed (`±1–2 m`) and upper window counts are observed in off-nadir imagery. |
| **3** | **GIS `R = 102 ft (31.09 m)` vs. Measured 3DEP LiDAR Crest `+28.26 m (92.7 ft)`** | Campus GIS attribute `R = 102` exceeds the 2018 USGS 3DEP classified point-cloud maximum (`+28.26 m` above `186.64 m` perimeter ground, or `+29.0 m` above lowest East grade `185.91 m`) by `~2.1–2.8 m`. | Cross-checked `8,278` LiDAR building returns across 4 cross-sections (`lidar_2018_cross_sections`) and projective proportions on `events_rawls_nw_wide` and `wm_rawls_hall_nw_daylight` (`vault crest is ~1.29x the +21.82 m North parapet = +28.15 m`). | Architectural building cross-section with NAVD88 / Purdue datum callouts. | **Resolved in favor of LiDAR + photo proportion (`+28.18 m` crest)**: both independent physical measurements (`LiDAR +28.18 m` and `photo ratio 1.29 × 21.82 m = +28.15 m`) agree within `3 cm`. |
