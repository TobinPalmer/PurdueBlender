# R198 — Redeemer Lutheran Church (`massing_redeemer_lutheran_church_2e5ce2f`)

## 1. Building Identity & Geospatial Contract
- **Official Name:** Redeemer Lutheran Church (Lutheran Church—Missouri Synod, organized December 31, 1953)
- **Address:** 510 East Lindberg Avenue (NE corner of N. Salisbury Street & E. Lindberg Avenue), West Lafayette, IN 47906
- **OpenStreetMap Feature:** Way `473799725` (`amenity=place_of_worship`, `religion=christian`, `denomination=lutheran`, center `40.4462252°N, -86.9138913°W`)
- **PurdueMap World-Space Contract:**
  - Scene: `Building_massing_redeemer_lutheran_church_2e5ce2f`
  - Collection: `Asset_massing_redeemer_lutheran_church_2e5ce2f`
  - Root Empty: `AssetRoot_massing_redeemer_lutheran_church_2e5ce2f` at `(0.0, 0.0, 0.0)` (world space preserved, `local_coordinates: false`)
  - Footprint Bounds: `X = [-25.9181, 7.2513]` (`33.17 m`), `Y = [2067.7869, 2112.0808]` (`44.29 m`), `Z = [0.0, ~8.4 m]` (main SW prow ridge peak `~7.8–8.0 m` plus fascia/cap; strictly within manifest Z envelope `[0.0, 16.0]`)
  - Exact 24-vertex GIS polygon (`V0`–`V23`) preserved to millimeter fidelity.

## 2. Architectural Massing & Photogrammetric Verification
Redeemer Lutheran Church is an expressive **Mid-Century Modern ecclesiastical complex** organized into three interlocking architectural volumes:

1. **Kite-Plan Sanctuary (`V15 – V16 – V9 – V14`) — Dramatic Sloping-Ridge Diagonal Gable:**
   - **Exact Kite Geometry:** `V15` (SW entry prow, `118.2°` obtuse), `V9` (NE chancel apex, `61.9°` acute), `V16` (NW low eave, `90.0°`), `V14` (SE low eave, `90.0°`).
   - **Diagonal Ridge Axis (`V15 -> V9`, length `29.18 m`, azimuth `53.96°`):** Two true flat triangular roof planes clad in architectural brown-charcoal asphalt shingles with crisp white soffited eaves and dark-bronze metal fascia/gutters.
   - **Photogrammetrically Proven Heights:**
     - **SW Entry Prow Peak (`V15`):** `Z = 7.80 m` (verified by brick-course count in `redeemer_blog_DSC00622.jpg` against `2.15 m` double entry doors: prow masonry rises to `~7.2 m`, ridge beam & roof cap to `~7.8–8.0 m`).
     - **NE Chancel Apex Peak (`V9`):** `Z = 5.80 m` (independently cross-verified by BOTH Esri z20 shadow ratio `58.2 px / 39.6 px × 3.9 m = 5.73 m` AND interior human-scale measurement against Pastor Townsend in `yt_streams_0_vY1vqwarPm8.jpg` & `redeemer_home_02_2018.jpg`).
     - **NW & SE Low Eave Corners (`V16` & `V14`):** `Z = 2.85 m` (verified by far-left gutter/downspout height in `redeemer_blog_DSC00622.jpg` and interior side-wall eave heights).
   - **SW Main Entry Prow (`V15`):** Sawtooth-quoined red-brown running-bond brick prow (`redeemer_blog_DSC00622.jpg`). Left WSW face (`V15->V16`, facing N. Salisbury St) carries the tall tapered brushed-aluminum **Cross**, sloped grid stained-glass gable window, and dark-bronze double entry doors. Right South face (`V15->V14`, facing E. Lindberg Ave) carries raised silver dimensional signage **`Redeemer / Lutheran / Church`**, matching sloped grid stained-glass gable window, and dark-bronze double entry doors opening onto the south entry plaza. Protruding white glulam ridge beam nose flanked by twin triangular louvered gable vents at peak.
   - **Side Chancel/Nave Window Walls (`V9->V8`, `10.54 m` & `V9->V10`, `14.32 m`):** Paired narrow vertical dark-bronze framed windows with amber/gold/green/frosted geometric mid-century stained glass (`3` pairs along NW wall `V9->V8`, `4` pairs along East wall `V9->V10`), rising cleanly with the roof plane toward the chancel.

2. **Stepped Sawtooth North Fellowship & Education Wing (`V0..V8, V17..V23`, axes `23.0°` / `113.1°`):**
   - Classic single-story Mid-Century Modern flat-roofed brick wing (`Z = 3.90 m` parapet with crisp white metal roof coping and dark EPDM membrane, verified via `39.6 px` Esri z20 shadow).
   - Three distinctive stepped sawtooth bays on the west facade (`V22-V23`, `V20-V21`, `V18-V19`) facing N. Salisbury St with ribbon classroom/fellowship aluminum windows, continuous limestone sills, and ground-level HVAC condenser units tucked into the SW bay (`esri_z20_building_zoom.png`).
   - North parking-lot entry (`V0-V1-V2-V3`) with glazed aluminum vestibule doors and canopy facing the striped parking lot; east stepped bays (`V4-V5`, `V6-V7`) opening onto the east concrete entry walkway linking the parking lot to the sanctuary.
   - Houses the **Fellowship Hall** (used for weekly hospitality, Lenten soup suppers, English for Life / EFL, Chinese Ministry gatherings, and Purdue Preschool Language Program), **Commercial Church Kitchen**, **3 Stepped Sunday School / Preschool Classrooms**, **Church Office & Pastor's Study**, **Restrooms**, and **Connecting Narthex Corridor**.

3. **Southeast Flat-Roofed Sacristy / Vestry / Mechanical Annex (`V10–V14`, `6.10 m × 9.82 m`):**
   - Single-story red-brown brick flat-roofed wing (`Z = 3.95 m` parapet with white coping and dark EPDM roof) attached to the SE edge (`V10->V14`) of the sanctuary.
   - Carries two rooftop packaged HVAC RTU units on insulated curbs (`esri_z20_building_zoom.png`, `google_z19_aerial.png`), service door on the east face, and houses the **Sacristy / Altar Guild Room**, **Music & Choir Robing Room**, and **Mechanical/Utility Room**.

## 3. Material Palette
- **Exterior Brickwork:** Warm mid-century red-brown variegated running-bond clay brick with light gray-buff mortar (`redeemer_blog_DSC00622.jpg`, `redeemer_classes_DSC03221.jpg`).
- **Sanctuary Reredos:** Stacked-bond red-brown brick with prominent protruding vertical pale-buff mortar fins (`redeemer_services_banner.jpg`).
- **Sanctuary Roof:** Architectural dark brown-charcoal composite asphalt shingles, crisp white vinyl/wood soffits, dark-bronze metal fascia, gutters, and downspouts.
- **Flat Roofs (North Wing & SE Annex):** Weathered dark charcoal EPDM membrane with crisp white perimeter metal coping and roof drains/vents.
- **Stained & Clear Glazing:** Dark bronze-anodized aluminum storefront frames; SW gable grids with blue/violet base -> ruby/amber center -> gold/clear crown; chancel side casements with frosted white + amber/gold/sage accent panes.
- **Interior Sanctuary Finishes:** Heavy warm honey-cedar glulam structural ridge beam & rafters, diagonal tongue-and-groove fir/cedar roof decking, crisp warm-white plaster upper walls, dark charcoal fin-tube baseboard convectors, warm muted taupe-gray commercial carpet in chancel & center aisle, polished warm-oak/cork-toned floor under pews, blond/limed-oak mid-century modern liturgical furniture & fan-angled pews with burgundy seat cushions, and brushed satin aluminum altar cross & candlesticks.
