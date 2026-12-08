# Grant Street Parking Garage (PGG) — Second-Pass Architectural Research Dossier

- **Building ID:** `massing_grant_street_parking_garage_pgg_f46c894`
- **Official Name:** Grant Street Parking Garage (Purdue Abbr: `PGG`, Building ID `95`, GIS `OBJECTID 216`)
- **Address:** 120 N. Grant Street, West Lafayette, IN 47906 (directly east across N. Grant Street from Purdue Memorial Union)
- **Constructed:** 1994–1995 (~1,450 spaces, 439,037 sq ft)
- **Manifest Contract:** Campus world coordinates (`identity`, meters), Scene `Building_massing_grant_street_parking_garage_pgg_f46c894`, Export Collection `Asset_massing_grant_street_parking_garage_pgg_f46c894`, Root Empty `AssetRoot_massing_grant_street_parking_garage_pgg_f46c894` at `(0, 0, 0)`.

## 1. Verified Sources (`audit/massing_grant_street_parking_garage_pgg_f46c894/second_pass/sources/` & `../sources/`)
1. **GIS Footprint (`../sources/purdue_gis_oid216_2026-10-26.json`):** 30-vertex Purdue CampusBuilding FeatureServer `OBJECTID 216` polygon (`X ∈ [296.36, 371.75]`, `Y ∈ [-292.76, -190.73]`, `75.39 m × 102.03 m`, exact corner tower & vestibule projections).
2. **Aerial Oblique (`../sources/arsee_grant_street_garage.jpg`):** High-angle SW aerial photograph by ARSEE Engineers showing the SW glazed elevator tower + gabled entry pavilion, South `ENTER` vehicular portal, West Grant St 7-bay facade, top open-air Level 5 parking deck, central concrete ramp parapets, 12 twin-head light poles, and SE corner tower.
3. **High-Resolution Orthophoto (`esri_z19_aerial_pgg.jpg`):** Stitched Esri World Imagery z19 leaf-off orthophoto confirming the exact rooftop 6-row angled 60° stall layout, 2 staggered central North–South ramp openings, 4 corner tower footprints (SW & NW chamfered glazed towers, SE 45° chamfered tower, NE recessed solid brick corner), and South/North vehicular entry/exit aprons.
4. **11 Multi-Angle Street View Photos (`sv_01..11`, 2015–2026 leaf-off & summer, indexed in `source_index.json`):**
   - `sv_01_sw_corner_hero.jpg`: SW corner hero showing chamfered smoked-bronze glazed SW elevator tower, gabled slate-roofed brick pedestrian entry pavilion, `VISITOR PARKING / GRANT STREET GARAGE` monument sign, and South 4-bay elevation.
   - `sv_02_west_grant_south.jpg` & `sv_03_west_grant_north.jpg`: Full 7-bay West Grant St facade (twin ground brick arches w/ dentil course, 3 coffered warm-buff precast spandrel tiers, top shallow brick arch parapet, full-height brick piers w/ pyramidal limestone caps).
   - `sv_04_nw_corner_tower.jpg`: NW corner hero confirming twin chamfered smoked-bronze glazed NW elevator/stair tower + matching gabled pedestrian pavilion at Grant St & W. North St.
   - `sv_05_north_facade_w.jpg` & `sv_06_north_facade_e.jpg`: Full 4-bay North facade along W. North St showing the 2-lane **`EXIT`** vehicular portal w/ barrier gates, pay kiosks, yellow bollards, and curved low brick landscape retaining walls.
   - `sv_07_ne_corner.jpg`: NE corner oblique showing the recessed solid stepped-brick NE corner stair bastion at W. North St & Andrew Pl and the full 8-bay East elevation.
   - `sv_08_south_entry_main.jpg`: Close-up of South facade 2-lane **`ENTER`** portal (bold dark-bronze `ENTER` lettering, twin ground brick arches, concrete center island, automated ticket gates & bollards).
   - `sv_09_se_corner_tower.jpg`: SE corner oblique showing the 45°-chamfered glazed SE stair tower and Andrew Pl secondary **`ENTER`** bay.
   - `sv_10_east_facade_s.jpg` & `sv_11_east_facade_n.jpg`: Full 8-bay East facade along Andrew Pl confirming twin ground brick arches, 3 coffered precast spandrel tiers, top brick arch parapet, and full-height brick piers.

## 2. Exact Architectural & Structural Specifications
- **Levels & Heights (5 Parking Decks Total):**
  - **Level 1 (Ground):** `Z = 0.00 m` (`3.60 m` story height; `7'-6"` published vehicle clearance).
  - **Level 2:** `Z = 3.60 m` (`3.15 m` story height; coffered precast spandrel tier 1).
  - **Level 3:** `Z = 6.75 m` (`3.15 m` story height; coffered precast spandrel tier 2).
  - **Level 4:** `Z = 9.90 m` (`3.15 m` story height; coffered precast spandrel tier 3).
  - **Level 5 (Open-Air Roof Deck):** `Z = 13.05 m`, framed by `1.45 m` perimeter parapet (`Z = 14.50 m`) featuring shallow segmental brick arches w/ cream limestone coping; brick piers rise to `Z = 15.25 m` w/ stepped limestone caps.
  - **Corner Towers:** SW & NW chamfered glazed elevator/stair towers `Z = 19.20 m` (w/ gabled slate-roofed pedestrian pavilions `Z = 0..6.20 m`), SE chamfered glazed stair tower `Z = 18.40 m`, NE solid brick corner bastion `Z = 16.20 m`.
- **Exterior Material Palette (Neutral Daylight Calibrated):**
  - Rich variegated Purdue red-brown tapestry running-bond brick (`PGG_Brick_Purdue`, True 3D Triplanar, dark clinker brick flecks matching `sv_05`/`sv_10`).
  - Warm sand-buff precast concrete spandrels with recessed rectangular coffers (`PGG_Precast_Spandrel`) + cream Indiana limestone coping/caps/arch soffits (`PGG_Limestone`).
  - Smoked dark-bronze architectural glass (`PGG_Glass_Smoked`) in dark-bronze mullions (`PGG_Frame_Bronze`) on SW, NW & SE corner towers.
  - Weathered warm light-grey broom-finished concrete decks (`PGG_Deck_Concrete`) with crisp white parking stall striping, blue ADA bays, yellow safety bumpers, and dark-bronze twin-head rooftop light poles.
- **Complete Walkable / Driveable Multi-Level Interior:**
  - All 5 concrete parking decks (`L1`–`L5`) connected by twin staggered continuous sloped vehicular ramps (`West-center` & `East-center` matching `esri_z19_aerial_pgg.jpg`) with solid concrete ramp parapets & safety striping.
  - Ribbed precast double-tee concrete ceilings & deep inverted-T structural girders across `L1`–`L4`.
  - Structural concrete columns with painted safety-yellow corner bumpers & packed Purdue `LEVEL 1–5 // PGG` wayfinding plaques.
  - Crisp 60° angled white parking stall striping, blue ADA accessible stalls, concrete wheel stops, and directional floor arrows on every level.
  - South `ENTER` & North `EXIT` automated vehicular portals with Purdue Gold ticket/payment kiosks, yellow steel bollards, overhead `CLEARANCE 7'-6"` hanging bars, and red/white/yellow barrier gate arms.
  - SW & NW 5-level glazed **Terrazzo Elevator Lobbies** (twin brushed-stainless elevators per core, glowing hall lanterns, call buttons, packed `PGG ELEVATOR LOBBY / DIRECTORY` plaques, glass entry doors, and adjoining multi-level code-compliant switchback concrete staircases w/ smooth sloped soffits, dark anti-slip nosings & dense steel safety balustrades) + SE glazed & NE brick corner egress stairwells.
  - 100% native illumination via overhead vapor-tight linear garage LED strips + invisible Cycles `AREA` lights (`visible_camera = visible_glossy = visible_transmission = False`) on every level, ramp, lobby, and stairwell.
