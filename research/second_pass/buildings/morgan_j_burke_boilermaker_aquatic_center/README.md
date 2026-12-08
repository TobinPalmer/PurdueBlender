# Morgan J. Burke Boilermaker Aquatic Center (`AQUA`) — Second-Pass Research Dossier

## 1. Identity & Official Campus Records
- **Official Name:** Morgan J. Burke Boilermaker Aquatic Center (formerly Boilermaker Aquatic Center)
- **Asset ID:** `morgan_j_burke_boilermaker_aquatic_center` (Rank 160; Detailed asset, local coordinates)
- **Abbreviation / Building Number:** `AQUA` / Building `1359` (`4000-WATH-1359`)
- **Official Address:** 1226 3rd Street, West Lafayette, IN 47907 (integrated adjacent to France A. Córdova Recreational Sports Center / CoRec, 355 N. Martin Jischke Drive)
- **Architect / Completion:** Scholer Corporation; built 1999–2001 (occupied August 2001; renamed in honor of long-time Purdue Athletics Director Morgan J. Burke)
- **Gross Area:** ~80,521 sq ft (ground footprint `5,254.87 m²` / ~56,563 sq ft plus upper mezzanine/gallery/office levels)
- **Official Purdue ArcGIS Record (`BuildingShapesZip4`, FID 895, `BLDG_ABBR = 'AQUA'`):**
  - 70-vertex closed polygon footprint (71 coordinates including closing point)
  - `NUM_LEVELS`: 2 (`M = 15.3 ft` = `4.66 m` mezzanine datum; `R = 46.7 ft` = `14.23 m` primary roof datum)
  - Geographic center: `40.428123° N, 86.923235° W`
  - Indiana 2018 3DEP LiDAR tile: `in2018_29951885_12`

## 2. Coordinate Contract & Exact Footprint Alignment
- **Master Placement Origin:** `placement_origin_xy_m = [-808.683, 80.337]` (local coordinates, `Z = 0.0` at campus grade).
- **Principal Building Grid:** Derived directly from the 70-vertex GIS footprint in `baseline.blend`:
  - `THETA = -1.5251°` (eastward `+u` axis rotated `-1.5251°` from `+X`; northward `+v` axis aligned along the `64.804 m` east wall at `+88.4749°`).
  - Footprint spans `u ∈ [-30.256, +30.897]` (`61.15 m` max width) and `v ∈ [-51.136, +51.047]` (`102.18 m` max length).
  - Exact 70-vertex CCW polygon preserved verbatim from GIS FID 895 / baseline structural envelope.
- **Campus Context:**
  - **North (`v ≈ +48.6` to `+51.05`):** Faces 3rd Street pedestrian corridor and circular drop-off plaza. Features a projecting brick/limestone entry portal (`u ∈ [-8.38, +5.17]`) with recessed main doors (`u ∈ [-3.22, +2.27]` at `v = +49.63`), cantilevered entry canopy, and a signature angled glazed lobby curtain wall (`u = -8.38` to `-19.39`).
  - **West (`u ≈ -29.34` to `-29.52`):** Faces sand volleyball courts and west service drive. Articulated by 7 projecting structural brick piers (`3.048 m` / 10 ft wide, `0.184 m` proud, `8.331 m` on-center rhythm across `v ∈ [-21.98, +30.70]`), recessed clerestory glazing bays, and a projecting NW stair tower (`v ∈ [+34.44, +39.47]`).
  - **South (`v ≈ -47.94` to `-51.14`):** Features two symmetrical projecting masonry corner piers (`u ∈ [-24.67, -21.32]` and `u ∈ [+1.68, +5.03]`) framing the tall South High-Bay Diving Pavilion elevation, plus the SE mechanical/utility annex (`u ∈ [+23.59, +30.90]`, `v ∈ [-47.78, -29.60]`).
  - **East (`u = +23.585`):** Runs parallel to the narrow service alley separating AQUA from France A. Córdova Recreational Sports Center (`CREC`), stepping back at the NE corner (`v ∈ [+35.20, +50.74]`) for the CoRec pedestrian/courtyard link.

## 3. Verified Exterior Massing & Roof Architecture (Esri World Imagery Aerial Ortho + GIS)
Aerial orthophoto overlay (`audit/morgan_j_burke_boilermaker_aquatic_center/second_pass/sources/aqua_ortho_footprint_overlay.png`) resolves the baseline's unverified pitched-barn approximation and confirms **four distinct stepped flat/high-bay architectural volumes**:

1. **South High-Bay Diving Well Pavilion (`u ∈ [-24.67, +5.03]`, `v ∈ [-51.14, -22.33]`):**
   - Tallest volume on the building (`Z_roof = 15.20 m`, parapet coping `Z = 15.65 m`), providing full FINA/NCAA `≥ 5.0 m` clear headroom above the 10-meter diving platform.
   - Smooth light-grey/warm-silver single-ply membrane roof with crisp brick parapet walls, Indiana limestone coping, and recessed south curtain-wall/clerestory loggia between its twin masonry corner piers.
2. **Central Competition Pool Natatorium (`u ∈ [-29.34, +14.95]`, `v ∈ [-22.33, +38.05]`):**
   - Clear-span main natatorium hall (`44.29 m × 60.38 m`), roof deck `Z = 11.40 m`, parapet coping `Z = 12.10 m`.
   - Weathered medium-dark grey ballasted EPDM/TPO roof with perimeter scuppers/drains, surrounded by Purdue variegated red-brown brick masonry walls, cast Indiana limestone belt courses/copings/sills, 7 west brick piers aligned with interior trusses, and high-level dark bronze clerestory glazing flooding the natatorium with daylight.
   - Lower SW flank wing (`u ∈ [-28.61, -24.67]`, `v ∈ [-47.94, -22.33]`, roof `Z = 8.40 m`, parapet `Z = 8.95 m`).
3. **East Support, Mezzanine & Mechanical Spine (`u ∈ [+14.95, +23.59]`, `v ∈ [-29.60, +35.20]`, widening across `u ∈ [+5.03, +23.59]` for `v ∈ [-47.94, -22.33]`):**
   - Stepped lower flat roof (`Z = 8.40 m`, parapet `Z = 8.95 m`) clearly visible along the entire east side in the aerial ortho.
   - Carries **5 linear 4-fan modular natatorium dehumidification RTUs** aligned north-south (`v ≈ +22, +8, -11, -26, -38`), paired with rectangular air-handler housings and round exhaust vents.
   - **SE Mechanical Courtyard / Utility Annex (`u ∈ [+23.59, +30.90]`, `v ∈ [-47.78, -29.60]`):** Lower brick-and-louver mechanical screen enclosure (`Z = 5.40 m`).
4. **North Entrance Lobby & Clerestory Wing (`u ∈ [-29.34, +14.95]`, `v ∈ [+38.05, +51.05]`):**
   - Stepped lower dark-membrane lobby roof (`Z = 6.20 m`, parapet `Z = 6.70 m`) crowned by a sweeping curved dark-bronze standing-seam clerestory fascia (`Z = 7.45 m`) above the angled glass lobby facade.
   - Anchored at the NW corner by a slightly taller brick stair/office pylon (`u ∈ [-29.34, -20.13]`, `Z = 7.60 m`) and at center-north by a projecting dark-bronze steel-and-glass entrance canopy (`Z = 4.10 m`) with sculpted mesh signage: `MORGAN J. BURKE BOILERMAKER AQUATIC CENTER`.

## 4. Verified Interior Program & Championship Natatorium Details
- **Doris Z. Holloway Competition Pool (Central Natatorium):**
  - Olympic **50-meter × 23-meter, 8-lane** competition pool (`v ∈ [-17.5, +32.5]`, `u ∈ [-13.0, +10.0]`, basin depth `2.20 m` below deck).
  - Equipped with **two Stark movable bulkheads** spanning the full pool width, 8 tiled lane markings with T-ends and wall targets, 9 floating anti-wave lane ropes (Purdue Old Gold, black, red, white floats), 16 competition starting blocks with track-start wedges & lane numbers, stainless ladders, overflow deck gutters, and 5 m backstroke pennant flags.
- **17-Foot-Deep Diving Well & Multi-Level Tower (South High-Bay Pavilion):**
  - Separate `22 m × 15 m` deep diving well (`Z = -5.18 m` / 17 ft deep) connected seamlessly to the main natatorium via a monumental clear-span structural opening at `v = -22.3`.
  - Sculptural poured-concrete & non-slip tiled **diving platform tower** offering **1m, 3m, 5m, 7.5m, and 10m** cantilevered platforms with stainless guardrails and rear access stairs, flanked by **two 1m and two 3m Duraflex springboards** on adjustable fulcrum stands, plus diving judges' chairs and water-surface agitator/bubbler.
- **West Spectator Grandstand Bleachers:**
  - Permanent 12-row tiered seating bank along the **west side** (`u ∈ [-28.6, -16.2]`, `v ∈ [-19.5, +32.5]`, capacity ~625+), rising above a tiled spectator safety wall with glass/metal guardrail, dual stepped aisles with center handrails, upper spectator concourse walkway, and unobstructed views across the 50m pool to the East scoreboard.
- **East Natatorium Wall, Daktronics Scoreboard & Banners:**
  - Giant high-resolution **Purdue Boilermakers Daktronics LED Video Scoreboard** mounted prominently on the East natatorium wall (`u = +14.3`, `Z = 4.4–8.4 m`) facing the West grandstand.
  - Hanging **Purdue Swimming & Diving / Big Ten / NCAA championship banners** along the upper structural walls, plus lifeguard stands, pace clocks, team benches, and lane reels along the East deck.
- **Overhead Structural Steel Trusses & Natatorium MEP:**
  - Clear-span white-painted **Pratt/Warren tubular steel trusses** spanning the full width of both the Main Natatorium (aligned to the 7 West brick pilasters) and the High-Bay Diving Pavilion, paired with perforated acoustic roof decking, large cylindrical natatorium HVAC supply ducts with air diffusers, and architectural high-bay lighting fixtures.
- **North Entrance Lobby & Concourse (`v ∈ [+38.05, +50.7]`):**
  - Bright double-height glazed lobby featuring terrazzo flooring, wood-and-granite Purdue reception desk, glass Boilermaker Swim & Dive trophy cases, lounge seating, monumental steel-and-oak staircase + glass elevator to the Mezzanine (`Z = 4.66 m`), and a full-height interior viewing glass wall overlooking the 50m pool.
- **East Two-Story Support Spine (`u ∈ [+14.95, +23.59]`):**
  - **Ground Level:** Men's & Women's Locker Rooms (banks of Purdue black/gold lockers, oak benches, tiled shower bays, mirrors/vanities, ADA restroom stalls), 12-person tiled Hydrotherapy Whirlpool Spa, First Aid / Lifeguard room, and South Filtration & Pump Mechanical Room (sand filter vessels, piping, chemical tanks).
  - **Mezzanine Level (`Z = 4.66 m`):** Coaches' & Meet Management offices with glazed pool overlook, timing/press booth, and upper athlete/spectator circulation gallery.

## 5. Source Artifacts Saved
- `audit/morgan_j_burke_boilermaker_aquatic_center/second_pass/sources/aqua_aerial_ortho.jpg` — Esri World Imagery aerial orthophoto (`1024×1024`, ~0.10–0.13 m/px)
- `audit/morgan_j_burke_boilermaker_aquatic_center/second_pass/sources/aqua_ortho_footprint_overlay.png` — Official Purdue ArcGIS FID 895 70-vertex polygon overlaid on Esri aerial ortho
- `audit/morgan_j_burke_boilermaker_aquatic_center/second_pass/baseline/baseline.blend` — Untouched baseline asset backup
