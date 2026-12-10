# Second-Pass Research Dossier: Jerry S. Rawls Hall (`rawls_hall`, `RAWL`)

## 1. Canonical Identity & Manifest Contract
- **Official Name:** Jerry S. Rawls Hall (`RAWL` — Mitchell E. Daniels, Jr. School of Business)
- **Address:** 100 S. Grant St., West Lafayette, IN 47907 (SE corner of State St. & S. Grant St.)
- **Architects / Year:** Goody, Clancy & Associates (Boston) with Scholer Corporation (Lafayette, IN), completed 2003 (`~128,000 sq ft`, 4 stories + skywalk to Krannert Building)
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `rawls_hall`
  - `kind`: `detailed` (**LOCAL coordinates around `(0, 0, 0)`**, translated in master scene to `placement_origin_xy_m = (323.6582336425781, -409.62242126464844)`, `0°` rotation)
  - `scene`: `Building_rawls_hall`
  - `collection`: `Asset_rawls_hall`
  - `root`: `AssetRoot_rawls_hall` at `(0, 0, 0)`
  - `file`: `modular/buildings/rawls_hall.blend`
  - **Exact 29-Vertex Purdue GIS FID 69 Local Footprint:** `X ∈ [-29.526, +48.502]` (`78.03 m`), `Y ∈ [-24.407, +20.790]` (`45.20 m`), aligned at `+0.625°` CCW along State St.
  - **Neighbor Clearance:** Krannert Building sits immediately West at `X = [-127.7, -48.2], Y = [-28.5, +21.3]` (our 4F pedestrian skywalk connects cleanly across S. Grant St. to `X = -48.15` without penetrating Krannert); Wood Street Garage sits South at `Y <= -33.8`.

## 2. Archived Primary Sources (31 SHA-256-Indexed Files)
All primary sources are archived in `audit/rawls_hall/second_pass/sources/` with hashes recorded in `source_index.json` (`scripts/fetch_rawls_sources.py`):
- **Aerial Imagery (Esri World Imagery):** `esri_z20_rawls_raw.jpg`, `esri_z20_rawls_overlay.jpg`, `esri_z19_rawls_context.jpg`
- **2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_30001885_12_ndhm.tif`):** `lidar_2018_ndhm_rawls.json`, `ndhm_rawls_heatmap.png`
- **360° Google Street View Survey (8 panoids, 24 `1200×800` wide, zoom & skyward-pitched frames across all 4 elevations):**
  - NW State & Grant main entry, 4-story glass-and-brise-soleil corner tower, silver barrel vault & Krannert skywalk: `gsv_01_*`, `gsv_up_01_nw_state_grant_2025-08.jpg`
  - North State St. limestone facade, ground-floor café storefronts, colored-glass railing & trees: `gsv_02_*`, `gsv_03_*`, `gsv_up_02_north_state_w_2025-08.jpg`
  - NE State & Sheetz corner loggia, granite steps & East brick wing: `gsv_04_*`, `gsv_up_04_ne_state_sheetz_2018-08.jpg`
  - West S. Grant St. banded tan-brick tower, skywalk underside & SW colonnade loggia: `gsv_05_*`, `gsv_06_*`, `gsv_up_05_*`, `gsv_up_06_*`
  - SE diagonal banded tan-brick auditorium facade, punched L2–L4 windows, courtyard & East Sheetz bike racks: `gsv_07_*`, `gsv_08_*`, `gsv_up_07_*`, `gsv_up_08_*`

## 3. Major Ground-Truth Corrections vs. Legacy 8.14/10 Model
1. **True Materiality (`gsv_up_01..08`):** Rawls Hall is **NOT red brick** — it pairs a **charcoal-gray honed granite base plinth (`Z = 0..1.5 m`)** with **smooth pale cream Indiana limestone** along the formal North State St. block, **warm tan-buff brick with crisp dark-charcoal horizontal pinstripe accent bands** across the West, SW, SE diagonal, and East wings, and **slate-green anodized aluminum window frames, sunshades & entry canopies**.
2. **True NW Corner (`gsv_up_01` & LiDAR `0.00 m` at `(-24.5, 16.5)`):** There is **NO curved NW rotunda** — the NW notch (`V0..V6`) is an open paved corner plaza framed by a recessed limestone entrance w/ slate-green canopy & carved `RAWLS HALL` inscription on the East side, and a dramatic **4-story square wrap-around glass curtain-wall tower wrapped in horizontal aluminum brise-soleil sunshade fins** directly beneath the projecting silver barrel-vault overhang!
3. **True Roof Elevations & 55 m Silver Metal Barrel Vault (`ndhm_rawls_heatmap.png` & `esri_z20`):**
   - Main limestone & brick parapet blocks sit at **`20.8–21.5 m`** (legacy was `24.08 m`, `~3 m` too tall!).
   - The signature **curved silver-gray standing-seam metal barrel-vault roof** spans **`X = -29.5..+24.5, Y = -4.2..+12.8`** (tapering diagonally on its SE edge), curving cleanly from `~25.0 m` eaves up to **`28.0 m`** center ridge (legacy was `31.22 m` and far too short in length!).
4. **True 4th-Floor Skywalk Position (`gsv_up_01`, `gsv_up_05`, `ndhm_rawls_heatmap.png`):** The glass-and-silver pedestrian skywalk exits the **South-West side of the barrel-vault pavilion at `Y = -3.8..-0.2`** (`Z = 15.6..20.6 m`, verified `20.62 m` LiDAR!), NOT at `Y = +2.5..+6.7` where the legacy model placed it!
5. **True SE Diagonal Facade (`gsv_up_07..08`):** Solid warm tan-buff pinstripe-banded brick enclosing the tiered lecture halls, accented by clean paired square punched windows on L2–L4 (NOT an invented 44-pane full-height glass curtain wall!).
6. **True SW & NE Entry Loggias (`gsv_up_04`, `gsv_up_06`):** SW pavilion features a 3-bay recessed covered columned ground-floor loggia with outdoor study tables/benches; NE State & Sheetz corner features a recessed columned corner entry loggia with wide charcoal-granite steps.

## 4. Coherent 4-Story "Three-Dimensional Town Square" Interior Plan
Following Goody Clancy's documented "3D town square" concept (`128,000 sq ft`, 4 stories):
- **Central 4-Story Sunlit Barrel-Vaulted Atrium (`Z = 0.08 -> 26.8 m`, `X = -24..+18, Y = -3..+11`):** Polished granite/terrazzo commons floor, limestone piers, monumental glass-and-oak open grand staircase, L2–L4 cantilevered mezzanine walkways with glass-and-steel balustrades, NW 4-story glass corner views, and soaring arched acoustic barrel-vault ceiling overhead.
- **Level 1 (`Z = 0.08..5.15 m`):** North State St. Sunlit Business Commons & Boiler Café (espresso bar, booths, study tables), **Room 1086 Tiered Case-Study Business Auditorium** (SE diagonal wing, 5 stepped mahogany writing tiers + swivel chairs + dual projection screens), SW Career & Advising Center Reception, and 4-Wall Subway-Tiled 1F ADA Restrooms.
- **Level 2 (`Z = 5.45..10.15 m`):** **Daniels School Finance & Trading Lab** (wrap-around LED stock ticker, dual-monitor Bloomberg-style financial workstations, market wall dashboards), Executive Case-Study Classroom, Team Breakout Rooms, Atrium Mezzanine Gallery & 2F ADA Restrooms.
- **Level 3 (`Z = 10.45..15.15 m`):** Graduate Seminar Room, Collaborative Student Team Study Pods, Faculty Office Suite (NE/East wing), Atrium Overlook Bridge & 3F ADA Restrooms.
- **Level 4 (`Z = 15.45..20.15 m`):** **4F Glass Pedestrian Skywalk Gallery** spanning directly into the diagonal-truss glass skywalk to Krannert Building (`X = -48.15..-29.5`), **Dean's Executive Boardroom** (NW 4F glass pavilion w/ panoramic views behind the aluminum sunshades, 14-seat walnut conference table, Daniels School wall crest), Faculty Suite & 4F ADA Restrooms.
