# Rank 135: France A. Córdova Recreational Sports Center (`CoRec` / `CREC`) — Second-Pass Architectural Research

- **Asset ID:** `massing_france_a_c_rdova_recreational_sports_center_ae69df0`
- **Asset File:** `modular/buildings/massing_france_a_c_rdova_recreational_sports_center_ae69df0.blend`
- **Address:** 355 N. Martin Jischke Drive, West Lafayette, IN 47906
- **Official Code / GIS:** `CREC` (alt `RSC`) | Purdue Campus GIS `OBJECTID 315` (`buildingidlong = 168`, `394,171 sq ft` gross, `24,564.8 m²` ground footprint)
- **Renovation Architect / Era:** Original 1957 Co-Rec Gymnasium extensively expanded & unified in **2008–2012** by **Moody Nolan** (`$98M`, dedicated October 12, 2012, **LEED Gold**).
- **Contract & Coordinate Frame:**
  - `Scene`: `Building_massing_france_a_c_rdova_recreational_sports_center_ae69df0`
  - `Collection`: `Asset_massing_france_a_c_rdova_recreational_sports_center_ae69df0`
  - `Coordinate Frame`: Campus-world meters (`identity` transform, tangent-plane origin `LAT0 = 40.4274, LON0 = -86.9137`), `X ∈ [-792.61, -692.22]` (`100.39 m`), `Y ∈ [17.02, 209.57]` (`192.55 m`), `Z ∈ [0.00, 17.85]`.
  - **Neighbor Boundary:** Adjacent **Morgan J. Burke Boilermaker Aquatic Center** (`massing_morgan_j_burke_boilermaker_aquatic_center_2e6697f.blend`, separate asset) occupies `X ∈ [-838.91, -784.12], Y ∈ [28.76, 130.91]`. CoRec joins cleanly along its West Aquatic Connector (`Y = 110..129, X = -784..-775`).
  - **Baseline Backup:** `audit/massing_france_a_c_rdova_recreational_sports_center_ae69df0/second_pass/baseline/massing_france_a_c_rdova_recreational_sports_center_ae69df0_baseline.blend` (SHA-256 `de8de341e0c7fab3304e7d73c0bcfa64f6b1e6a7d1c95097e93e15c8d7003051`, excluded by `.gitignore`).

## 1. Verified 2018 3DEP LiDAR Roof Elevations (`ndhm_heights_2018.json`)
Measured from Indiana 2018 5-ft QL2 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`), correcting the legacy first-pass guesses by 3–4.5 m across major zones:

| Zone | Campus X Range (m) | Campus Y Range (m) | Measured LiDAR Roof (m) | Architectural Function |
|---|---|---|---|---|
| **North Historic Brick Gymnasium** | `-776 .. -698` | `155 .. 209` | **`11.1 – 11.6 m`** | Gold & Black Gyms (37,000 sq ft), twin projecting NW/NE brick towers + North silver corrugated metal attic fascia |
| **NW Angled Glazed Feature Wing** | `-790 .. -772` | `143 .. 174` | **`13.4 – 13.7 m`** | Moody Nolan angled clear curtain-wall wing overlooking West Roundabout Plaza + aluminum screen fence |
| **West Cantilevered Atrium Portal** | `-785 .. -768` | `126 .. 144` | **`15.4 – 15.9 m`** | Dramatic NW-peaking limestone-framed glass portal + dark/silver `FRANCE A. CÓRDOVA` entrance canopy |
| **Central Diagonal Atrium Spine & East Cantilevered Prow** | `-768 .. -692.2` | `121 .. 155` | **`15.2 m` (N) → `16.4 m` (SE prow)** | Soaring 3-story sunlit central concourse uniting East & West entrances, 55-ft Climbing Pinnacle, Bouldering Wall, Elevated Atrium Track, Feature Gym & silver entry canopy |
| **Central High-Bay Gyms Core (West MAC / East Upper Gym + Upper Track)** | `-775 .. -718` | `58 .. 121` | **`16.5 – 17.8 m`** | Tallest massing in the complex: Multi-Activity Court (MAC, 15,000 sq ft), Upper Gym (18,000 sq ft), 4th-Floor Upper Track, silver ribbed-metal SW mechanical overhang |
| **SE 3-Story Glazed Fitness Wing** | `-718 .. -701` | `76 .. 121` | **`13.2 – 13.9 m`** | 6 tall limestone-pilastered clear glass curtainwall bays facing Jischke Dr., 3 stacked Cardio & Strength Fitness decks |
| **SE Red-Brick Wing** | `-718 .. -704` | `34 .. 76` | **`9.9 – 10.1 m`** | Warm Purdue red-brown brick block w/ limestone coping, glazed South connector stair & iconic `PERSISTENTLY PURSUING GIANT LEAPS` climber mural |
| **SW Historic Brick Wing** | `-770 .. -746` | `30 .. 62` | **`11.1 – 11.2 m`** | Purdue red-brown brick block over concrete plinth flanking SW loading drive |
| **South Cantilevered Wellness & Admin Pavilion** | `-755 .. -715` | `18 .. 32` | **`9.8 – 10.2 m`** | Sleek 2.5-story cream-limestone & silver-mullion glazed pavilion hovering over recessed basement clerestory ribbon w/ horizontal brushed-aluminum sunshades |
| **West Aquatic Connector** | `-784 .. -775` | `110 .. 129` | **`10.1 – 10.3 m`** | Enclosed link to adjacent Morgan J. Burke Boilermaker Aquatic Center |

## 2. Exterior Architectural Finishes (Verified via 10 Encircling Street View Photos + Moody Nolan & Wikimedia Hero Photos)
1. **East Hero Entrance (`sv_01`, `architect_east_entry_reference.jpg`, `wikimedia_exterior_reference.jpg`):** Deep cream Indiana limestone/precast cantilevered hood sloping upward from `15.2 m` (N) to `16.4 m` (SE apex), crystal-clear 3-story silver-mullion glass curtain wall revealing the **55-ft sculpted natural-rock Climbing Pinnacle** and cylindrical silver columns inside, projecting silver entrance canopy bearing bold dark architectural lettering **`FRANCE A. CÓRDOVA RECREATIONAL SPORTS CENTER`**, recessed glazed vestibule doors, North brushed-aluminum horizontal louver grille, concrete plaza benches & low dark-green juniper beds.
2. **SE 3-Story Glazed Fitness Wing (`sv_02`, `wikimedia_exterior_reference.jpg`):** 6 vertical glass curtain-wall bays separated by slender full-height warm cream Indiana limestone piers (`Z = 0..13.6 m`), limestone base plinth & roof fascia, revealing 3 lit cardio/weight decks.
3. **South Wellness Pavilion & SE Mural Wing (`sv_04`, `sv_05`, `sv_06`):** Cantilevered cream-limestone surround framing 2-story glass with horizontal brushed-aluminum solar louvers (`Z = 5.4 m`) & vertical sun-fins over a recessed basement clerestory band (`Z = 0..1.5 m`); adjacent SE red-brick wing with recessed glazed stair connector & bold **`PERSISTENTLY PURSUING GIANT LEAPS`** climber mural; SW brick wing under the towering projecting silver ribbed-metal Upper Gym mechanical overhang with twin stacked square louvers.
4. **West Roundabout Entrance & NW Angled Wing (`sv_07`, `sv_08`, `sv_09`):** Twin cream-limestone cantilevered West Atrium Portal rising to a sharp NW peak (`15.8 m`) with dark/silver **`FRANCE A. CÓRDOVA RECREATIONAL SPORTS CENTER`** canopy over triple glazed doors, flanked by the angled `13.5 m` silver-mullion glass Feature Pavilion with aluminum screen fence & bike racks, and the NW brick tower with large maroon louver banks & silver-pillared NW entry canopy.
5. **North Historic 1957 Gymnasium Elevation (`sv_03`, `sv_09`, `sv_10`):** Deep variegated Purdue red-brown brick (`11.6 m`) with twin projecting NW & NE corner brick towers flanking the recessed North wall crowned by a continuous tall brushed-silver corrugated metal clerestory/attic fascia (`Z = 8.4..11.4 m`), recessed maroon/bronze louvers & low brick utility bumpouts.

## 3. Authentic Multi-Level Walkable Interior Program (5-Level CoRec Neighborhoods)
1. **Soaring 3-Story Central Diagonal Atrium & Concourse (`L1–L3`, `Y = 121..155`):**
   - Polished light terrazzo concourse connecting East & West Main Entrances (`FRANCE A. CÓRDOVA` welcome desk, turnstile/Boilermaker ID check-in gates, Boiler Bistro / Freshens wellness snack bar, lounge seating, monumental open terrazzo-and-glass architectural stair linking L1–L3, cylindrical silver structural columns).
   - **Iconic 55-Foot Sculpted Natural-Rock Climbing Pinnacle (`Z = 0.2..15.0 m`) + 12-ft Bouldering Wall** directly visible through the East Atrium glass curtain wall (`architect_east_entry_reference.jpg`!), with faceted sandstone/limestone rock reliefs, crash mats, colorful climbing holds, top-rope anchor stations & safety harness counter!
   - **Elevated Suspended Indoor Atrium Jogging Track (`L2/L3`, `Z = 8.4 m`)** looping cleanly around the upper Atrium & gyms with Purdue Old Gold & charcoal Mondo running lanes, glass-and-stainless guardrails & overhead linear LED lighting!
2. **SE 3-Story Glazed Fitness Neighborhoods (`L1–L3`, `X = -718..-701, Y = 76..121`):**
   - Stacked open cardio & strength decks visible right through the 6 limestone-pilastered Jischke Dr. glass bays: rows of sculpted 3D commercial treadmills, ellipticals, spin bikes, squat/power racks, free-weight dumbbell racks, weight benches, rubberized athletic flooring & linear ceiling LED strips!
3. **North Historic Gymnasium — Gold & Black Gyms (`L1`, `X = -776..-698, Y = 155..206`):**
   - Expansive gleaming maple hardwood courts (`4` full basketball/volleyball courts) with crisp Purdue Black & Gold court lines, center Boiler `P` logos, suspended steel basketball backboards/hoops, padded wall mats, spectator bleachers & exposed painted-steel roof trusses w/ high-bay LED fixtures!
4. **Central High-Bay Gyms — Feature Gym, MAC (Multi-Activity Court) & Upper Gym (`L1 & L3`, `X = -774..-718, Y = 58..120`):**
   - Glass-walled **Feature Gym** overlooking the central concourse, **MAC** indoor soccer/pickleball/floor-hockey court with dasher boards & goals, **Upper Gym** (3 maple courts on upper deck), plus **4th-Floor Upper Running Track**!
5. **South Wellness & Admin Pavilion + Locker/Restroom Suites (`L1–L2`, `X = -755..-704, Y = 18..76`):**
   - Bright daylit **Wellness Suite & Demonstration Kitchen**, Group-X studios with mirrors & barre, Recreation Administration offices (walnut desks, 5-star caster swivel chairs, conference room, glass walls overlooking W. 3rd St.), plus full **Tiled Locker Rooms & ADA Restrooms** (rows of Purdue black/gold lockers, oak benches, 3D hollow recessed porcelain vanity basins, mirrors, grounded floor-pilastered toilet stalls w/ ajar center door & tiled showers)!

## 4. Primary Sources (`audit/massing_france_a_c_rdova_recreational_sports_center_ae69df0/second_pass/sources/`)
All 18 verified primary files indexed with SHA-256 checksums in `source_index.json` (Esri z19 aerial + GIS 315 overlay, Indiana Current Imagery, Purdue GIS Feature 315 JSON, 2018 3DEP LiDAR NDHM height matrix, Moody Nolan twilight hero photo, Wikimedia SE oblique photo, and 10 encircling Street View rectilinear views `sv_01..sv_10`).
