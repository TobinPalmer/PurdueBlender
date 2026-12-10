# Rank 78: Roy L. Whistler Hall of Agricultural Research (`massing_whistler_hall_6f6bf8d`, `WSLR`)

## 1. Official Identity & Manifest Contract
- **Official Building Name:** Roy L. Whistler Hall of Agricultural Research (`WSLR`)
- **Street Address:** 170 S. University Street, West Lafayette, IN 47907
- **Purdue GIS Feature ID:** `FID 84` (`31` exact perimeter vertices; plan area `2,338.37 m²`)
- **Historical Context:** Constructed and dedicated in **1983** as the *Agricultural Research Building*; renamed in **1997** in honor of Purdue Professor Emeritus **Roy L. Whistler** (pioneer of carbohydrate chemistry). Houses the **Whistler Center for Carbohydrate Research**, **Purdue Electron Microscopy Center** (`WSLR S042–S062`), **WSLR 116** seminar auditorium, Biochemistry / Agronomy / Food Science / Entomology laboratories, and the attached **South Glass Research Greenhouse**.
- **Manifest Placement Contract (`kind = detailed`, LOCAL Coordinates):**
  - `id`: `massing_whistler_hall_6f6bf8d`
  - `file`: `modular/buildings/massing_whistler_hall_6f6bf8d.blend`
  - `scene`: `Building_massing_whistler_hall_6f6bf8d`
  - `collection`: `Asset_massing_whistler_hall_6f6bf8d`
  - `root`: `AssetRoot_massing_whistler_hall_6f6bf8d` at `(0, 0, 0)`
  - `placement_origin_world_xy_m`: `[-156.3102, -497.0114]` (`lon = -86.91554305, lat = 40.42292403`)
  - Exact 31-vertex local bounds: `X = [-15.8554, +15.8554]` (`31.71 m`), `Y = [-43.3878, +43.3878]` (`86.78 m`).

## 2. Critical Ground-Truth Findings vs Legacy `8.9/10` Model
Archived 2019–2023 Google Street View captures (`sv_01..08`), 2023 Indiana IGIO 6-inch leaf-off orthophoto (`indiana_ortho_6in_wslr_overlay.jpg`), and 2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_29951880_12_ndhm.tif`) reveal that the legacy `8.9/10` `.blend` mistook a 2015 photo of **Hansen Life Sciences Research Building (HANS)** across S. University Street for Whistler Hall, extruding the entire 31-vertex footprint to a fictional 4-story `16.2 m` brick block with precast bands and a fake gable. Real **170 S. University St.** is unmistakably different:

| Element | Legacy `8.9/10` Model (Erroneous) | Real Ground Truth (`sv_01..06`, 6-in Ortho, 2018 LiDAR) |
|---|---|---|
| **Main Parapet Height** | Estimated `16.20 m` (4 full above-grade stories) | **2 above-grade stories + daylit basement/sub-basement:** LiDAR `p50 = 10.0–10.9 m`, `p75 = 10.9–11.3 m`, `p90 = 11.6–12.15 m` -> parapet `10.85 m`, center/SW mechanical crown `11.60 m`, rooftop exhaust stacks `13.60 m` |
| **South Footprint (`Y = -43.39..-31.5`)** | Extruded as solid `16.2 m` brick tower | **Iconic Attached South Glass Research Greenhouse** (`sv_05`, `sv_06`, 6-in ortho): `1.15 m` russet-brick knee wall + limestone sill + galvanized aluminum glazed walls (`3.15 m`) + asymmetric sloped glass gable roof (`peak = 6.20 m`) housing interior steel trusses, grow-lights & plant-research benches |
| **Facade Masonry & Glazing** | Precast concrete belt courses + 207 punched squares | **1983 Late-Modernist dark russet-mahogany running-bond brick** (`#5C2E24`), ZERO precast horizontal belts; sleek **dark-bronze continuous horizontal ribbon windows** (`1F: Z=2.65..3.35`, `2F: Z=6.75..7.55`, basement grade strip `0.10..0.68`) + **tall 12-pane NW curtain wall** (`Y=+10.2..+26.0, Z=1.15..3.55`, `sv_02_zoom`) + recessed NW glazed main entry (`sv_01_zoom`) |
| **Signature Sloped Metal Accents** | Fake East central gable (`19.35 m`) | **Twin 45° sloped crimson-red standing-seam metal mansard/entry accent roofs** at the stepped SW stair/entry pavilion (`sv_04`, `sv_05_zoom`, `Y = -33.5..-27.7`) |
| **Rooftop Profile** | Bare flat roof | Light-gray flat laboratory membrane roof crowned by an **iconic galvanized-silver fume-hood exhaust manifold spine** along the East roof edge (`X = +8.5..+14.8`) + 3 transverse silver exhaust trunks & strobic-air vertical stacks (`13.6 m`) |
| **North Link (`Y = +34..+43.4`)** | Full `16.2 m` extrusion | Stepped lower `8.85 m` russet-brick connector joining Biochemistry Building (`BCHM`) cleanly inside FID 84 bounds |

## 3. Primary Source Index (`27` SHA-256-Indexed Files)
All primary sources are archived in `audit/massing_whistler_hall_6f6bf8d/second_pass/sources/` with full SHA-256 hashes in `source_index.json`:
- `purdue_gis_fid84_wgs84.json` & `wslr_footprint_local.json` — Official 31-vertex Purdue GIS FID 84 geometry in local coordinates (`X=[-15.8554, +15.8554]`, `Y=[-43.3878, +43.3878]`).
- `indiana_ortho_6in_wslr.jpg` & `indiana_ortho_6in_wslr_overlay.jpg` — 2023 Indiana IGIO 6-inch leaf-off orthophoto resolving the South Glass Greenhouse, crimson SW sloped metal accents, rooftop fume-hood exhaust spine, and SW landscaped bench plaza.
- `esri_z19_wslr.jpg`, `esri_z20_wslr.jpg`, `esri_z20_wslr_overlay.jpg` — High-resolution Esri World Imagery context & labeled vertex overlay.
- `ndhm_heights_wslr_2018.json` & `ndhm_wslr_heatmap.png` — 2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_29951880_12_ndhm.tif`) establishing exact surveyed per-wing heights (`mid p50=10.88 m, p90=12.15 m, max=13.69 m`; `north p50=9.06 m`; `south p25=6.31 m` greenhouse ridge).
- `sv_01..08_wide/zoom.jpg` & `gsv_metadata.json` — 16 horizon-leveled multi-angle 2017–2023 Google Street View captures along S. University St., Agricultural Mall Dr. & East service plaza documenting every brick bay, dark-bronze ribbon window, 12-pane NW curtain wall, crimson standing-seam sloped accent roofs, SW landscaped courtyard benches, and the full South Glass Research Greenhouse.

## 4. Authentic Multi-Level Architectural Interior Program
- **Level 1 (`Z = 0.02..4.35 m`):**
  1. **NW Main Entry Lobby & Whistler Heritage Atrium:** Terrazzo floor, backlit `ROY L. WHISTLER HALL` architectural signage, Roy L. Whistler tribute plaque, carbohydrate molecular model display case, modern seating along the 12-pane NW curtain wall, and grounded oak/steel main staircase (`L1 -> L2`).
  2. **WSLR 116 Tiered Seminar & Lecture Auditorium:** 5 tiered rows of dark-crimson/charcoal theater seats w/ oak writing tablets, acoustic oak-slat wall paneling, walnut lectern, and dual projection screens (`PURDUE COLLEGE OF AGRICULTURE • DATA-DRIVEN AGRICULTURE SEMINAR — WSLR 116`).
  3. **Purdue Electron Microscopy Center (`WSLR S042/120` Suite):** Twin towering stainless/slate TEM & SEM electron microscope columns on isolation tables, dual-monitor control consoles displaying real high-contrast cellular/starch micrographs, and specimen prep benches.
  4. **Attached South Glass Research Greenhouse (`Y = -43.2..-31.8`):** Concrete floor w/ central drain, 4 rolling galvanized benches stocked with multi-frond potted hybrid corn, soybean & wheat research plants, overhead suspended LED grow-light bars, galvanized steel gable roof trusses & louvers!
  5. **1F 4-Wall Subway-Tiled ADA Restroom:** Frosted East window, articulated 3-sink Shaker vanity w/ hollow recessed undermount porcelain bowls & chrome drains, commercial Sloan flushometer toilets clear of stainless ADA grab bars, stainless towel dispenser & waste bin.
- **Level 2 (`Z = 4.55..9.85 m`):**
  6. **Whistler Center Wet Biochemistry & Carbohydrate Research Lab:** 3 black-epoxy island lab benches w/ reagent racks, microscopes, analytical balances & stools; 4 articulated walk-in stainless & glass Chemical Fume Hoods w/ yellow safety stripes; connected OSHA green safety shower & eyewash station; `BIOSAFETY LEVEL 2` wall chart.
  7. **Food Science & Agronomy Analytical Chemistry Lab:** HPLC / Mass Spectrometry instrument benches, glowing chromatogram displays, stainless fume hoods & hollow-basin lab sink stations.
  8. **Faculty Research Offices & Graduate Colloquium Suite:** Dual-monitor executive desks, stocked scientific journal bookcases, seminar table w/ `WHISTLER HALL RESEARCH COLLOQUIUM` whiteboard, and L2 4-wall subway-tiled ADA Restroom.
  9. **Double-Loaded Research Corridor:** Terrazzo flooring, continuous baseboards, walnut/bronze framed lab doors, directory boards & LED ceiling troffers.
