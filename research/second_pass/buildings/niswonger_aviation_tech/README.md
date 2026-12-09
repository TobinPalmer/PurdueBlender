# Rank 197 — Niswonger Aviation Technology Building (`niswonger_aviation_tech`)

## 1. Identity & Manifest Contract

| Field | Authoritative Value |
|---|---|
| **Official Name** | Niswonger Aviation Technology Building (`NISW`) |
| **Address** | 1401 Aviation Drive, Purdue University Airport, West Lafayette, IN 47907 |
| **Original Construction / Addition** | 1934 (Historic Purdue University Airport Hangar No. 1 / Terminal, Amelia Earhart era) + 2009–2010 $7.5M, 18,200 sq ft MSKTD & Associates Addition & Renovation (dedicated Sept. 2009) |
| **Manifest ID** | `niswonger_aviation_tech` |
| **Manifest File** | `modular/buildings/niswonger_aviation_tech.blend` |
| **Manifest Scene** | `Building_niswonger_aviation_tech` |
| **Manifest Collection** | `Asset_niswonger_aviation_tech` |
| **Manifest Root** | `AssetRoot_niswonger_aviation_tech` at `(0.0, 0.0, 0.0)` |
| **Coordinate Kind** | `detailed` (**LOCAL** meters: `X` east, `Y` north, `Z` up) |
| **Master Placement Origin** | `placement_origin_xy_m = (-1325.0, -1229.5)`, zero rotation, unit scale (`lat = 40.4163274°`, `lon = -86.9293230°`) |
| **Authoritative Footprint** | OpenStreetMap `way 256667242` (17 vertices, closed CCW ring, `3,517.8 m²`, local `X ∈ [-40.59, 20.06]`, `Y ∈ [-30.73, 43.05]`, strictly inside manifest `[-50, 50] × [-65.5, 65.5]` bounds) |

---

## 2. Verified Primary Sources Archived (`audit/niswonger_aviation_tech/second_pass/sources/`)

1. **`osm_way_256667242_raw.json` & `nisw_footprint_local.json`** — Authoritative 17-vertex closed polygon for Niswonger Aviation Technology Building converted directly to exact local `(x, y)` coordinates relative to `(-1325.0, -1229.5)`.
2. **`esri_z19_nisw_aerial.jpg`, `esri_z19_nisw_overlay.jpg`, `esri_z20_nisw_aerial.jpg`, `esri_z20_nisw_overlay.jpg`** — High-resolution Esri World Imagery z19 & z20 stitched aerial mosaics + registered local-XY 10 m grid overlays proving sub-meter alignment of all 17 footprint edges.
3. **`indiana_ortho_6in.jpg`** — Indiana IGIO 2023 6-inch leaf-off statewide orthophoto (`DynamicWebMercator/Indiana_2023_Imagery`), unambiguously resolving the diagonal standing-seam silver shed roof, NW flat dark EPDM addition, East 2-story HVAC AHU cluster (twin 8-fan chillers + 4 east rooftop units), South historic 1934 wing, and projecting South octagonal control tower shadow.
4. **`msktd_project_page.html`, `msktd_images/msktd_01..06`, `msktd_contact_sheet.jpg`** — Official MSKTD & Associates (architect of record) high-resolution (`1500×1000`) exterior and interior architectural photographs:
   - `msktd_04_a52b7514.jpg`: Hero NW/West entrance elevation from Aviation Drive drop-off circle (red Purdue brick, dark charcoal metal horizontal accent band & raised silver `NISWONGER AVIATION TECHNOLOGY` lettering, horizontal brushed champagne-silver ACM fascia canopy, recessed 5-bay teal-blue glass storefront w/ champagne double doors, soaring mono-slope silver-clad wing/shed clerestory roof, black security fence to tarmac, yellow curb & neat boxwood/spruce plantings).
   - `msktd_05_95242e78.jpg`: Close-up West Entrance Plaza & glass vestibule framed by red-brick piers beneath the soaring triangular teal-blue clerestory gable.
   - `msktd_06_e4fd681c.jpg`: Iconic diagonal Clerestory Atrium looking ESE — polished speckled terrazzo w/ dark border bands, cherry/sapele architectural wood wall bays w/ recessed display alcoves & bench ledges (North), preserved historic 1934 red-brick exterior wall w/ multi-pane industrial windows & raised historic **`PURDUE UNIVERSITY AIRPORT`** wall lettering (South), gunmetal steel I-beam columns & transfer beam, towering clerestory glass ribbon, sloped white corrugated metal roof deck on exposed steel rafters, and champagne ACM column wrap w/ framed aircraft photography.
   - `msktd_01_7bb3539b.jpg`: Diagonal Atrium looking West toward the recessed glass entry vestibule and red-brick entrance pier.
   - `msktd_02_17d4bd13.jpg`: Atrium Student Café / Collaboration Lounge — checkered charcoal/slate floor tile, red-brick structural piers, tall glass curtain wall, exposed white open-web joists & suspended linear LEDs, blonde-oak serving counter, circular cherry cafe tables & dark curved chairs.
   - `msktd_03_4d2b35c2.jpg`: 85-seat Tiered Multimedia Aviation Lecture Hall (Rooms 149 & 187) — stepped tiers w/ continuous white laminate study counters, ergonomic black 5-star swivel chairs, terracotta-orange acoustic architectural side walls w/ geometric glowing sconces, white coffered acoustic ceiling, front chalkboard, motorized projection screen & lectern.
5. **`purdue_bot_2019_airport_hvac.pdf`** — Purdue Board of Trustees (August 2019) official project authorization documenting Niswonger/Airport AHU replacement, acoustic window upgrades, and overhead door repairs.

---

## 3. Architectural Massing & Roof Datums (Local Coordinates)

All elevations sit cleanly inside `Z ∈ [0.00, 10.20]` m (matching manifest vertical envelope):
- **Zone A — 2009 NW Classroom & Admin Addition (`X = -38..+4.1, Y = +18..+41.4`):** 1-story variegated red-orange Purdue brick (`Z = 0.0..5.20 m`) w/ champagne metal parapet coping, charcoal horizontal window/signage accent band (`Z = 1.65..2.45 m`), brushed champagne-silver ACM cantilevered entry fascia (`Z = 3.85..4.45 m`), and dark EPDM flat roof (`Z = 4.95..5.15 m`).
- **Zone B — 2009 Diagonal Standing-Seam Silver Clerestory Atrium (`X = -40.6..+4.5`, tapered plan `Y_S ≈ 7.46..6.50`, `Y_N ≈ 21.8..11.8`):** Mono-slope silver standing-seam metal roof sweeping cleanly up from `Z = 5.45 m` (North eave) to `Z = 9.25 m` (West cantilevered wing peak) and `Z = 8.45 m` (East clerestory ridge), supported on exposed gunmetal steel frames above continuous teal-blue clerestory glazing.
- **Zone C — 1934 Historic Hangar No. 1 / South-Center Wing (`X = -26.3..+4.2, Y = -27.2..+6.5`):** Historic red brick & limestone trim (`Z = 6.60 m` main bay, stepping down to `4.85 m` along South tarmac apron `Y = -27.2..-20.5`), featuring multi-pane industrial steel-sash windows facing the West & South airport tarmac and the preserved interior North facade (`PURDUE UNIVERSITY AIRPORT`) inside the Atrium.
- **Zone C2 — 1934 South Chamfered Octagonal Historic Control Tower (`X = -14.85..-6.41, Y = -28.84..-19.8`, `e05..e07`):** 3-story red-brick & Indiana-limestone Streamline Moderne octagonal observation bay rising to `Z = 9.85 m` with wrap-around panoramic observation glazing (`Z = 6.95..8.95 m`) and central rooftop beacon/hatch (`Z = 10.18 m`).
- **Zone D — East 2-Story Spine & Mechanical Service Wing (`X = +4.2..+20.0, Y = -30.7..+43.0`):** Red Purdue brick (`Z = 6.90 m` South half; `Z = 7.40 m` North half) carrying the source-verified 2019 rooftop HVAC cluster (`X = 6..15, Y = 12..21`: twin 8-fan galvanized chiller banks on steel dunnage + 4 louvered east AHUs at `Y = 17, 22, 27, 32`).

---

## 4. Complete Walkable Interior Program (`r01` Museum-Grade Target)

Every room inside the 17-vertex envelope is partitioned, furnished, lit with invisible native Cycles AREA lights + physical fixtures, and finished with zero raw exterior brick indoors (except the purposefully preserved historic 1934 interior courtyard wall in the Atrium matching `msktd_06`!):
1. **Iconic Diagonal Clerestory Atrium & Heritage Gallery** (`int_01`, `int_02`, matching `msktd_01` & `msktd_06`): Polished speckled terrazzo w/ dark border bands, cherry wood display bays w/ recessed illuminated alcoves & benches, preserved 1934 red-brick South wall w/ `PURDUE UNIVERSITY AIRPORT` lettering & multi-pane windows, exposed gunmetal steel columns/rafters, sloped white corrugated deck, champagne ACM feature column w/ framed aircraft art, suspended international student flags & scale Purdue aircraft display!
2. **Atrium Student Collaboration Café / Lounge** (`int_03`, matching `msktd_02`): Checkered charcoal/slate tile, red-brick piers, tall entrance glass, blonde-oak serving counter, circular cherry cafe tables w/ curved dark chairs, white open-web ceiling joists & linear LEDs!
3. **Room 149 & Room 187 — Dual 85-Seat Tiered Aviation Lecture Halls** (`int_04`, matching `msktd_03`): Terraced seating tiers w/ continuous white laminate study counters, ergonomic black 5-star swivel chairs, terracotta-orange acoustic wall panels w/ geometric sconces, white coffered acoustic ceiling, front chalkboard, projection screen & aviation lectern!
4. **Holleman-Niswonger Flight Simulator Bay** (`int_05`): Enclosed dark-acoustic simulator bay housing two full-cockpit **CRJ-700 / Embraer Phenom / Boeing Jet Flight Training Devices (FTDs)** with sculpted fuselage nose cones, curved wrap-around visual projection domes showing Purdue Airport Runway 10/28 approach, dual flight yokes, glowing glass-cockpit PFD/MFD instrument panels, pilot seats & instructor operator stations (IOS)!
5. **Air Traffic Control (ATC) Tower & TRACON Radar Simulation Lab** (`int_06`): Curved 180° panoramic airport tower cab projection screen overlooking runways + 6 dual-screen ATC TRACON radar scope workstations with glowing green vector displays, headsets & ergonomic chairs!
6. **Avionics & Unmanned Aerial Systems (UAS) Computer Lab** (`int_07`): Anti-static benches, oscilloscopes, active avionics schematic monitors, circuit test rigs, quadcopter/fixed-wing UAS airframes & framed FAA airspace sectional chart!
7. **Aircraft Propulsion & Composites / Turbine Lab** (`int_08`): High-bay concrete floor inside the historic South Hangar wing with a mounted cutaway **turbofan jet engine on a steel test stand**, composite wing-rib layup tables, red tool chests, overhead bridge crane beam & multi-pane tarmac windows!
8. **School of Aviation & Transportation Technology Main Suite & Advising Offices** (`int_09`): Warm oak reception desk, Purdue Polytechnic / SATT wall branding, glass-fronted advising offices & aviation conference room!
9. **3rd-Level Historic 1934 Observation / Flight Operations Deck** (`int_10`): Inside the South octagonal tower (`Z = 6.75..9.55 m`) with panoramic runway windows, flight dispatch console & weather radar screens!
10. **Tiled ADA Student Restrooms** (`int_11`): 4-wall ceramic subway tile wainscot, tile floor grid, 2×4 ACT ceiling w/ troffers, closed oak privacy door w/ stainless kickplate, articulated 4-sink granite/oak vanity w/ curved gooseneck faucets, pure metallic reflective mirror, visible brushed-stainless towel dispenser & waste bin, and wide-open ADA stall revealing hollow porcelain toilet, Sloan flushometer, rear+side stainless grab bars & TP dispenser!
11. **Main East-West Academic Corridor & Aviation Heritage Showcase** (`int_12`): Polished terrazzo spine connecting Atrium, Lecture Halls, Labs & Restrooms w/ bronze door casings, flight-board departure display & aircraft model vitrines!
12. **Full L1 & L2 Architectural Floorplan Cutaways** (`plan_01`, `plan_02`): 100% populated, brightly lit corner-to-corner architectural plans!
