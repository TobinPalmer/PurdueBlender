# Second-Pass Architectural & Interior Research Dossier: 3rd and West (`massing_3rd_and_west_ffa3d05`)

- **Rank / Asset ID:** Rank 201 — `massing_3rd_and_west_ffa3d05`
- **Official Building Name:** 3rd & West (also *3rd and West*, Purdue University Residences / Discovery Park District)
- **Address:** 1401 3rd Street, West Lafayette, IN 47906 (corner of West Third Street & McCormick Road, West Campus / Discovery Park District)
- **Opened / Architect / Developer / Builder:** August 2025 | Solomon Cordwell Buenz (**SCB**) | Purdue Research Foundation (**PRF**) + American Campus Communities (**ACC**) | Marous Brothers Construction
- **Scale & Program:** 5 stories, 325,000 sq ft, **401 furnished apartment units** (studios, 1-BR, 2-BR, 4-BR with 100% bedroom-bathroom parity), **984 beds**, plus a full-length transparent ground-floor Amenity Bar linking **two landscaped interior courtyards** (public North Courtyard & private South Courtyard with outdoor kitchen and hammock grove).
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_3rd_and_west_ffa3d05`
  - `kind`: `massing` (**WORLD campus coordinates**, identity placement transform)
  - `file`: `buildings/massing_3rd_and_west_ffa3d05.blend`
  - `scene`: `Building_massing_3rd_and_west_ffa3d05`
  - `collection`: `Asset_massing_3rd_and_west_ffa3d05`
  - `exterior_bounds_world_m`: `X = [-1417.2445, -1308.6445]` (`108.60 m`), `Y = [-104.3110, -12.8362]` (`91.47 m`), `Z = [0.0, 18.0]` (`18.90 m` w/ parapets).

---

## 1. Primary Sources Archived (`audit/massing_3rd_and_west_ffa3d05/second_pass/sources/`)

All **31 SHA-256-indexed primary sources** are archived in `audit/massing_3rd_and_west_ffa3d05/second_pass/sources/source_index.json`:

1. **Authoritative Footprint & Aerial Context:**
   - `osm_way_1324500897_snapshot.json` & `osm_way_1324500897_geometry.json` — 14-vertex CCW G-shaped courtyard footprint locked to the existing `.blend` world ring (`0.0000 m` match).
   - `esri_z19_3rd_and_west.jpg` & `esri_z19_3rd_and_west_osm_overlay.jpg` — Esri World Imagery z19 aerial with labeled `V0..V13` overlay confirming McCormick Rd (West, `V0–V1`), 3rd St (North, `V0–V13`), East Campus Dr & Parking Garage (East, `V2–V3`), and South service road (`V1–V2`).
2. **Completed 2025 DJI Drone Aerials & Elevations (Discovery Park District):**
   - `dpd_drone_01_0034.jpg` — SE corner (`V2`) & East elevation (`V2–V3`) looking North toward Intramural Fields (Parking Garage on right): cantilevered dark roof canopy over 4-story brick corner + F5 charcoal metal, F1 brick base + F2–F5 horizontal white/charcoal window ribbons.
   - `dpd_drone_02_0038.jpg` — NE corner of East Wing (`V3`) & bent Central Amenity Bar (`V3–V4–V5`): full-height Norman brick pier w/ bold gold+white `3rd & West` logo over `1401` glazed entry, 5-story vertical corner glass strip, 100% floor-to-ceiling F1 curtain wall, F2–F5 horizontal white/charcoal ribbons.
   - `dpd_drone_03_0048.jpg` & `dpd_drone_04_0055.jpg` — South Courtyard & Rooftops: bright white TPO flat roofs with organized rows of silver rooftop VRF condensers + stair/elevator bulkheads; South Wing inner wall (`V9–V10`) alternating vertical Norman brick piers + warm stone F1 base + white fiber-cement panels + F5 charcoal band; Central Bar South glazed wall + outdoor kitchen patio & gravel bioswales.
   - `dpd_drone_05_0061.jpg` — West elevation along McCormick Road (`V0–V1`) looking South: NW corner brick/charcoal tower w/ cantilevered roof canopy, alternating vertical brick piers + white panels + central 5-story glazed column + F5 charcoal crown.
   - `dpd_ext_east_elev.jpg`, `dpd_ext_north_elev.jpg`, `dpd_ext_exterior.jpg`, `dpd_ext_hero2.jpg`, `dpd_ext_signage_courtyard.jpg`, `dpd_ext_courtyard.jpg`, `dpd_ext_landscape.jpg`, `purdue_3rd_west_exterior.png` — Ground-level hero photography of the NE 3rd & McCormick public brick-paver plaza, 5-story glazed NE Study Column (`V13`), 3-bay stepped North elevation along 3rd Street, North Courtyard diagonal concrete/brick paths & bike racks, and South Courtyard outdoor kitchen grill island + hammock grove.
3. **Completed 2025 Interior Photography (Discovery Park District):**
   - `dpd_int_lobby1.jpg`, `dpd_int_lobby2.jpg`, `dpd_int_mosaic_floor.jpg` — Grand Main Lobby: iconic **Purdue Boilermaker Special locomotive hex-tile mosaic** inlaid in light-oak parquet flooring, charcoal reception wall with backlit `3rd & West` logo & brass-lit framed gallery, walnut/brass reception desk with twin white mushroom dome lamps, 4-tier spiral gold drum chandelier inside LED cove coffer, and 4 caramel-bouclé channeled barrel armchairs facing the North Courtyard curtain wall.
   - `dpd_int_common_area.jpg`, `dpd_int_common_area2.jpg`, `dpd_int_amenity_bar.jpg` — Central Amenity Bar Social Commons: oversized matte-black dome pendant lamps, fluted-pedestal oval oak tables w/ houndstooth sculptural chairs, mustard-gold U-shaped banquette wrapped by oak high-top counter & walnut barstools, oak wall cabinetry, dual-courtyard glass walls.
   - `dpd_int_booths.jpg` — Signature row of matte-black **arched timber portals** framing high-back houndstooth & cognac-leather study booths with globe brass pendants over charcoal/cream geometric tile looking into the South Courtyard.
   - `dpd_int_meeting.jpg` & `dpd_int_study.jpg` — Glass-walled Conference Room with bold black-and-white graphic **bookshelf mural wall**, round fluted-oak table & cognac swivel chairs; Leasing / Study Suite with black-framed glass partitions, woven grey carpet, oak desks & round table.
   - `dpd_int_mail.jpg` — Signature **Purdue-gold metal mailbox islands** inside monolithic matte-charcoal stone counters w/ white dome lamps, clustered brushed-brass tapered cone pendants & black parcel lockers.
   - `dpd_int_unit_kitchen.jpg` & `dpd_int_unit_beds.jpg` — Showcase furnished apartment: two-tone kitchen (weathered-oak lowers + white Shaker uppers), dark charcoal quartz peninsula w/ undermount stainless sink & black gooseneck faucet, stainless Whirlpool range/microwave/dishwasher, twin white cylinder pendants, cognac-leather L-sectional sofa, and silver-steel loftable bunk beds w/ navy mattresses, oak drawers & study desks.

---

## 2. Exact Footprint Vertices & Elevation Massing Plan

Exact 14-vertex CCW campus world ring (identical to `modular/buildings/massing_3rd_and_west_ffa3d05.blend`):

| Vertex | World X (m) | World Y (m) | Architectural Landmark |
|---:|---:|---:|---|
| V0 | `-1417.2445` | `-14.0910` | NW corner (3rd St & McCormick Rd) — 4F brick + 5F charcoal + cantilevered roof canopy |
| V1 | `-1416.4135` | `-104.3110` | SW corner (McCormick Rd) — 4F brick + 5F charcoal + cantilevered roof canopy |
| V2 | `-1308.6445` | `-104.0556` | SE corner (East Dr) — 4F brick + 5F charcoal + cantilevered roof canopy |
| V3 | `-1309.2043` | `-49.3573` | NE corner of East Wing — full-height Norman brick pier, gold+white `3rd & West` sign, `1401` Main Lobby entry |
| V4 | `-1339.3884` | `-50.2789` | Central Amenity Bar North bend vertex |
| V5 | `-1380.9626` | `-56.1862` | Central Amenity Bar NW tip (glazed bridge into West Courtyard) |
| V6 | `-1379.7498` | `-69.4999` | Central Amenity Bar SW tip |
| V7 | `-1339.6768` | `-64.5476` | Central Amenity Bar South bend vertex |
| V8 | `-1325.5983` | `-68.2674` | East Wing inner South Courtyard NE corner |
| V9 | `-1325.1403` | `-89.1651` | Inner South Courtyard SE corner |
| V10 | `-1402.1228` | `-89.8647` | Inner South Courtyard SW corner |
| V11 | `-1401.2917` | `-30.4472` | Inner North Courtyard NW corner |
| V12 | `-1317.5582` | `-28.9259` | North Wing East end South corner (brick w/ slot window + F5 glazed study loft) |
| V13 | `-1317.3971` | `-12.8362` | North Wing NE corner — **iconic 5-story full-height glass Corner Study Column** |

### Vertical Datum (5 Stories)
- **F1 (Ground Floor — Amenities & Ground Units):** `Z = 0.00 m -> 4.20 m`
- **F2–F5 (4 Residential Floors + Corner Study Columns):** `Z = 4.20 -> 7.65 -> 11.10 -> 14.55 -> 18.00 m` (`3.45 m` floor-to-floor)
- **Roof Deck & Charcoal Parapet:** `Z = 18.00 m` white TPO membrane, `18.85 m` charcoal metal coping, `19.20 m` cantilevered canopies at V0/V1/V2, plus 4 rooftop elevator/stair bulkheads (`20.8 m`) and organized VRF condenser arrays.

---

## 3. Second-Pass Exterior & Walkable Interior Scope

### Exterior Corrections Over Legacy First-Pass (`8.1/10` generic box)
- Replace generic white shell + floating flat red rectangles with **exact SCB facade articulation** on all 14 edges:
  - **V3 NE Brick Pier + Gold/White `3rd & West` Sign + `1401` Recessed Glazed Main Entry** & vertical 5-story corner glass strip.
  - **V13 Iconic 5-Story Glazed Corner Study Column** + V12–V13 Brick End Wall w/ vertical window slot & F5 glazed corner loft.
  - **North Facade (`V13–V0`):** 3-bay stepped projection rhythm, F1 Norman brick, F2–F4 white fiber-cement + vertical charcoal piers, F5 continuous charcoal band, NW cantilevered canopy.
  - **West Facade (`V0–V1`):** Alternating vertical Norman brick piers + white panels + central 5-story glazed column + F5 charcoal band + NW/SW cantilevered canopies.
  - **East (`V3–V2`) & Central Bar (`V3–V4–V5`, `V6–V7–V8`):** F1 100% floor-to-ceiling transparent dark-bronze curtain wall across the entire Central Bar, F2–F5 crisp horizontal white fiber-cement + dark window/charcoal ribbons, SE cantilevered canopy.
  - **South Courtyard (`V9–V10`):** Alternating vertical brick piers + warm-grey stone F1 base + white fiber-cement + F5 charcoal band.
  - **Site & Both Courtyards:** NE brick-paver Public Plaza w/ concrete seat walls, pole lamps, U-loop bike racks; North Courtyard diagonal concrete/brick paths, gravel bioswales, native plantings & organic multi-cluster deciduous trees; South Courtyard outdoor kitchen grill island, yellow/charcoal dining tables, brick terrace & **hammock grove**; white TPO roofs w/ VRF condensers & bulkheads.

### Walkable Multi-Story Interior Program (F1 Amenity Hub + F2–F5 Residential Floors)
1. **Grand Main Lobby (`V3–V4`, East end of Central Bar):** Boilermaker Special locomotive hex-tile mosaic in light-oak parquet, charcoal feature wall w/ `3rd & West` backlit sign & framed gallery, walnut/brass front desk w/ twin mushroom lamps, recessed LED ceiling coffer w/ 4-tier spiral gold chandelier, 4 caramel channeled armchairs facing North Courtyard glass.
2. **Social Commons Lounge (Central Bar Mid):** Oversized matte-black dome pendants, fluted-pedestal oval oak tables w/ sculpted chairs, mustard-gold U-shaped banquette + oak high-top counter & walnut barstools, oak wall cabinetry.
3. **Arched Study Booth Corridor (Central Bar South):** Row of 4 matte-black arched timber portals along South Courtyard glass w/ high-back houndstooth/cognac booths, round oak tables & warm globe pendants on geometric charcoal/cream tile.
4. **Glass-Walled Bookshelf Conference Room & Leasing Suite (Central Bar West):** Bold B&W graphic bookshelf mural wall, round fluted-oak meeting table & cognac swivel chairs; adjacent Leasing/Study suite w/ oak desks, monitors & Purdue Basketball framed print.
5. **Purdue-Gold Mailroom & Parcel Lounge (East Wing North F1):** Vibrant Purdue-gold mailbox islands inside matte-charcoal stone counters w/ white dome lamps, brushed-brass cone pendant clusters & black parcel lockers.
6. **24/7 Fitness Center & Yoga Studio (East Wing Mid/South F1):** Rubber gym floor, treadmills, squat racks, dumbbell rack w/ bench, mirrored wall & warm wood-floored Yoga Studio w/ mats.
7. **Indoor Community Kitchen & Game Lounge (West Wing F1):** Quartz island, stainless appliances, dining table, pool/billiards & media TV lounge.
8. **1F Ground-Floor Tiled ADA Restroom (East Wing Core F1):** 4-wall glossy white subway tile, frosted privacy glazing, articulated double-sink vanity w/ hollow porcelain bowls & faucets, reflective mirror, stainless towel/bin, grounded stall w/ open door exposing sculpted porcelain toilet & chrome ADA grab bars.
9. **NE Corner 5-Story Glass Study Column (`V13`, F1–F5):** Stacked sunlit study lounges visible straight through the NE glass tower from 3rd Street!
10. **Showcase Furnished Apartment Suite (`F2` — Kitchen/Living, Bedroom & En-Suite Bath) + Complete Partitioned F1–F5 Corridors & Stairwells:** Faithful 1:1 recreation of `dpd_int_unit_kitchen.jpg` & `dpd_int_unit_beds.jpg` (two-tone weathered-oak/white Shaker kitchen, charcoal quartz peninsula w/ undermount sink & black gooseneck faucet, stainless Whirlpool range/microwave/dishwasher, white cylinder pendants, cognac L-sectional sofa; silver-steel bunk bed w/ navy mattresses & oak drawers, study desks; tiled en-suite bathroom).
