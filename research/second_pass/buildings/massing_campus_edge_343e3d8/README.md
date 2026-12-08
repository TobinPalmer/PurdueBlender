# Second-Pass Architectural Research Dossier — Campus Edge on Pierce (`massing_campus_edge_343e3d8`)

- **Rank / Building:** Rank 145 — **Campus Edge on Pierce**
- **Asset ID:** `massing_campus_edge_343e3d8`
- **Asset Path:** `modular/buildings/massing_campus_edge_343e3d8.blend`
- **Contract:** `Scene = Building_massing_campus_edge_343e3d8`, `Collection = Asset_massing_campus_edge_343e3d8`, `Root = AssetRoot_massing_campus_edge_343e3d8` at `(0.0, 0.0, 0.0)`, identity campus world space (`SW = (392.081, -579.357)`, rotated `+0.5828°` CCW).
- **Address:** 134 Pierce Street, West Lafayette, IN 47906 (NE corner of Pierce St. & W. Wood St., directly across Pierce St. from Grant Street Parking Garage & Chauncey Hill)
- **Developer / Operator:** American Campus Communities (ACC), opened Fall 2018
- **Footprint & Georeferencing:** Indiana 2018 LiDAR Building Footprint `OBJECTID 407824` (13-vertex polygon, `40.08 m` E–W × `92.01 m` W side / `75.07 m` E side, diagonal North lot line `v(u) = 92.01 - 0.42278 * u`), cross-verified with OSM Way `886359911` (`0.914` IoU) and Indiana 2023 DynamicWebMercator Orthophoto (`orthophoto_uv_grid.png`).
- **Elevation & Height Calibration:** Indiana 2018 5-ft 3DEP LiDAR NDHM (`in2018_30001880_12.tif`):
  - Courtyard decks (North Pool & South Social Courtyards): `9.85–10.30 m` (5th–25th percentile in courtyard bands) → **`Z = 10.05 m`** (top of 3-story podium + cantilevered brick spandrel beam!).
  - Main Roof Deck & Parapet: `35.90–36.27 m` median across North/Mid/South bands → **`Z = 35.60 m` roof membrane / `Z = 36.45 m` parapet coping**.
  - North Stair/Elevator Penthouse Bulkhead: `39.67 m` (95th percentile in North band, confirmed visually in `sv_05` & `sv_09`) → **`Z = 38.80 m`**.

---

## 1. Major Corrections vs Legacy First-Pass Massing

The legacy first-pass asset (`audit/massing_campus_edge_343e3d8/`) had four major structural errors corrected from primary orthophoto + GSV evidence:
1. **True Backwards-E (`∃`) High-Rise Plan (Not Three Detached Slabs):** `orthophoto_uv_grid.png` and `sv_07_se_corner_wood_st_2019.jpg` prove Campus Edge is a **single continuous 11-story backwards-E (`∃`) building** with an unbroken full-height East spine (`u = 22.0..40.08 m`, `v = 0.0..75.07/82.7 m`) and three West-projecting wings (`South v=0.0..17.6`, `Middle v=31.6..47.4`, `North v=64.6..v_north(u)`) framing two deep elevated West-facing amenity courtyards above the 3-story podium.
2. **Full South Wood Street Wing Restored:** The legacy model terminated its South tower at `Y = -563.36` (`16 m` short of Wood St.!), leaving an empty flat podium slab along Wood St. Both `orthophoto_uv_grid.png` and `sv_01_2019` / `sv_06_2019` / `sv_07_2019` confirm the full 11-story South wing runs flush to the South Wood St. property line (`v = 0.00`), overhanging the SW and SE corner porticos on massive cylindrical charcoal concrete columns.
3. **True 11-Story Massing (`3-Story Podium + 8-Story Tower`):** Verified by counting every window tier on `sv_06_2019` (3 stories below the yellow-ochre cantilevered soffit: `L1` walk-up townhomes/lobby/fitness + `L2` + `L3`, capped by the `1.0 m` cantilevered red-brick spandrel at `Z = 9.05..10.05 m`) and `sv_01_2019` / `sv_07_2019` (8 tower stories `L4..L11` above the brick cantilever, `Z = 10.05..35.60 m`).
4. **Purge Stray Preview Objects & Add Full 11-Level Walkable Interior:** Legacy `.blend` included stray `CE_Preview_Camera`, `CE_Footprint_Camera`, `CE_Preview_Ground_Plane`, and `CE_Preview_Key` in `Campus_Edge_Preview_Setup` and had zero interiors. Second pass removes all stray objects and builds complete walkable interiors across `L1..L11`.

---

## 2. Verified Exterior Architecture & Material Palette

Cross-verified across official American Campus Communities gallery (`official_gallery_07..11`), scaffolding-free August 2019 GSV (`sv_01_2019`, `sv_06_2019`, `sv_07_2019`), July 2023 GSV (`sv_01..sv_07`, `sv_09`, `sv_11` — showing summer maintenance panel scaffolding), and March 2026 Chauncey Ave GSV (`sv_08`):
- **Cladding System:**
  - **Ironspot Variegated Red-Russet Flashed Brick** (warm dark red-brown masonry accented with scattered charcoal-black flashed bricks, `sv_06_2019`): podium piers along Pierce St. & Wood St., iconic `1.0 m` cantilevered spandrel beams wrapping all three West wings & South elevation (`Z = 9.05..10.05 m`), full-height courtyard-facing inner returns of South & Middle wings, lower-half (`L4..L8`) of North wing, South Wood St. East half (`L4..L8`), and SE corner + mid-East spine (`L4..L7`, `sv_07_2019`).
  - **Dark Pewter / Charcoal Corrugated Metal Siding:** Vertical ribs across the 3-story podium (`L1..L3`, `sv_06_2019`); horizontal corrugated metal cladding across the upper 8-story residential towers (`L4..L11`, `official_gallery_07`, `08`, `11`, `sv_01_2019`, `sv_07_2019`), punctuated by **dark charcoal-slate vertical spandrel ribbons** uniting vertical window stacks and black aluminum window mullions.
  - **Warm Ochre-Yellow Cantilevered Soffits (`sv_01_2019`, `sv_06_2019`, `sv_07_2019`):** Bright golden-ochre underside beneath the SW & SE cantilevered corner porticos and beneath all three West-projecting wing overhangs (`Z = 9.05 m`).
  - **Monumental Structural Columns:** SW corner cylindrical dark-charcoal column resting on a square flashed red-brick pedestal (`u=1.4, v=1.4`); SE corner full-height cylindrical dark-charcoal column (`u=38.6, v=1.4`).
  - **Projecting Black-Steel & Clear-Glass Balconies:** Two vertical stacks (`L4..L11`) on the South Wood St. facade, two vertical stacks on the East spine, one vertical stack on the NE diagonal North facade (`sv_05`, `sv_09`), and inset Juliet/projecting balconies facing inside BOTH West courtyards (`sv_02`, `sv_03`, `official_gallery_08`, `11`).
  - **Transparent Acrylic Infinity-Edge Swimming Pool Window:** Glowing blue pool edge clearly visible from Pierce St. projecting above the North Courtyard podium wall (`sv_03_west_mid_pierce.jpg`, `v = 51..58, Z = 10.05..11.20 m`).
  - **Architectural Signage:** `"CAMPUS EDGE ON PIERCE"` gold-square + white lettering fascia signs on the cantilevered SW & NW brick spandrel corners (`sv_01_2019`, `sv_05`), plus the gold-and-white graphic square badge at the SE top parapet (`sv_07_2019`).
  - **Streetscape:** Cast-in-place board-formed concrete sidewalk planters with evergreen shrubs and ornamental street trees, black steel walk-up canopies along Pierce St. & Wood St., and bike racks at the SW corner.
  - **Roofscape (`Z = 35.60 m`):** Light reflective white-gray TPO roof membrane, dark charcoal metal coping, North & South mechanical/stair penthouses (`Z = 38.6 m`), and neatly grouped rows of rooftop HVAC condenser racks matching `orthophoto_uv_grid.png`.

---

## 3. Verified Interior & Amenity Program (`L1..L11`)

Matched directly to official Campus Edge on Pierce interior photographs (`official_gallery_01`, `05`, `06`, `08..18`):
- **Level 1 (`Z = 0.00..3.45 m`):**
  - **Main Pierce St. Leasing Lobby & Elevator Hall** (`v = 47..64, u = 2.6..22.0`): Wood & quartz reception desk w/ `"CAMPUS EDGE ON PIERCE"` wall branding, lounge seating, parcel lockers/mailroom, twin stainless elevators, cased fire stairwell.
  - **24-Hour Fitness Center** (`v = 29..47, u = 2.6..22.0`, `official_gallery_12`): Pale gray structural columns, signature **angular yellow-gold linear ceiling LED bars**, mirrored back wall, row of cardio treadmills/ellipticals facing Pierce St., strength benches, cable stations, dumbbell racks + Yoga/Cycling Studio & Cedar Sauna alcove.
  - **Walk-Up Street-Level Townhomes (`RH-01..RH-10`)** along Pierce St. & Wood St. (`sv_06_2019`) + East Bike Storage & Service/Utility Core.
- **Levels 2 & 3 (`Z = 3.45..6.25 m`, `6.25..9.05 m`):** Full podium residential & townhome upper floors with double-loaded carpeted corridors, cased walnut unit doors w/ brass hardware, twin elevator lobbies, enclosed 4-sided North & South switchback stairwells, and furnished apartments.
- **Level 4 (`Z = 10.05..13.55 m` — Signature Amenity & Courtyard Deck Level):**
  - **North Pool Courtyard Deck (`u = 2.5..22.0, v = 47.4..64.6`, `official_gallery_08`, `sv_03`):** Turquoise swimming pool w/ transparent acrylic infinity-edge window over Pierce St., raised yellow-tiled waterfall hot tub, stainless entry rails, 14 bright yellow sun loungers, circular fire-bowl bench, black metal pole lamps, pool rules signs, and horizontal cedar TV screen wall.
  - **Upgraded Academic Success Center & Resident Clubhouse (`u = 22.0..39.8, v = 47.4..64.6`, `official_gallery_01`):** Dark-teal coffered ceiling w/ Edison bulb lights, warm fluted walnut study-pod wall w/ 4 rounded-frame glass study rooms (whiteboards, tables, chairs), checkered cream/beige tile floor, brown tufted velvet sofa w/ teal pillows, cognac club chairs, sports TV, and full-height glass doors opening directly onto the Pool Courtyard!
  - **South Social Courtyard Deck (`u = 3.2..22.0, v = 17.6..31.6`, `official_gallery_09..11`):** Cedar wood deck + concrete grill terrace, industrial steel-beam pergola w/ glowing string lights, horizontal cedar slat screens w/ 4 outdoor flat-screen TVs, concrete linear fire-pit table w/ royal-blue outdoor sectionals, lime-green Adirondack chairs & poufs, built-in stainless BBQ counter w/ orange/teal bar stools, and iconic orange-legged blue ping-pong table!
  - **L4 Showcase Residential Units** in South, Middle & North wings.
- **Levels 5–11 (`Z = 13.55..35.60 m` — 7 Typical Backwards-E High-Rise Residential Floors):**
  - Double-loaded carpeted E-shaped corridors w/ linear ceiling lights, cased walnut apartment doors on both sides, twin elevator lobbies, and twin enclosed 4-sided switchback stairwells.
  - Furnished Studio, 1BR, 2BR, and 4BR showcase student apartments matching `official_gallery_13..18`: light-oak wood-plank flooring, two-tone white-upper / light-oak-lower modern kitchens w/ quartz counters, recessed stainless sinks & stainless appliances (fridge, range, microwave, dishwasher), wood-and-steel dining islands w/ 4 black bar stools, charcoal-leather sectional sofas w/ geometric rugs & coffee tables, sunlit corner bedrooms w/ platform storage beds, desks & ergonomic chairs, and tiled en-suite bathrooms w/ light-oak vanities, recessed oval sinks, framed mirrors, two-piece toilets & subway-tiled walk-in showers.

---

## 4. Primary Sources Inventory

- **New Second-Pass Sources (`audit/massing_campus_edge_343e3d8/second_pass/sources/`, 16 files):**
  - `sv_01_sw_corner_pierce_wood_2019.jpg`, `sv_06_south_wood_st_2019.jpg`, `sv_07_se_corner_wood_st_2019.jpg` (scaffolding-free August 2019 GSV)
  - `sv_01..sv_07`, `sv_09`, `sv_11` (July 2023 GSV encircling Pierce St. & Wood St.)
  - `sv_08_east_chauncey.jpg` (March 2026 Chauncey Ave GSV), `sv_10_ne_state_chauncey.jpg` (May 2026 State/Chauncey GSV)
  - `orthophoto_uv_grid.png` (calibrated 5 m local `(u,v)` grid overlaid on Indiana 2023 Orthophoto + GIS footprint)
  - `footprint_local_uv.json`, `gsv_metadata.json`, `source_index.json`
- **Preserved Legacy Primary Snapshots (`audit/massing_campus_edge_343e3d8/sources/`, read-only):**
  - `indiana_2016_2020_building_footprints_point_query_2026-10-25.json` (`OBJECTID 407824`), `openstreetmap_way_886359911_full.json`, `indiana_2018_tippecanoe_ndhm_in2018_30001880_12.tif`, `indiana_2023_orthophoto_campus_edge.jpg`, and `official_gallery_01..18.jpg` (American Campus Communities official gallery).
