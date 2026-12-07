# Second-Pass Architectural Research Dossier — University Street Parking Garage (PGU)

- **Building Name:** University Street Parking Garage (PGU)
- **Address:** 201 N. University Street, West Lafayette, IN 47907 (bounded by 2nd St South, N. University St East, 3rd St North, N. Russell St West)
- **Stable ID:** `massing_university_street_parking_garage_pgu_be81bec`
- **Export Collection / Scene:** `Asset_massing_university_street_parking_garage_pgu_be81bec` / `Building_massing_university_street_parking_garage_pgu_be81bec`
- **Coordinate System:** **`local_coordinates: true`** centered at `(0, 0, 0)` in local meters (`placement_origin_xy_m = [-303.865845, -72.763426]` in Purdue campus master; exact 35-vertex official GIS footprint spanning `X = [-41.181, 41.181]`, `Y = [-47.965, 47.965]`, axis tilt `-1.582°` clockwise).
- **Baseline Backup:** `audit/massing_university_street_parking_garage_pgu_be81bec/second_pass/baseline/massing_university_street_parking_garage_pgu_be81bec_baseline.blend`

---

## 1. Verified Multi-Angle Source Corpus (`second_pass/sources/`)
17 real verified photographic and aerial sources indexed in `audit/massing_university_street_parking_garage_pgu_be81bec/second_pass/sources/source_index.json`:
- **Roof / Plan Aerial:** `indiana_current_ortho_pgu.jpg` (Indiana GIO Current 6-inch orthophoto, 2023–2025).
- **South Facade (2nd St) & SE/SW Corners:** `sv_01_se_corner_oblique.jpg`, `sv_02_south_east_half.jpg`, `sv_03_south_west_half.jpg`, `sv_04_sw_corner_oblique.jpg` (leaf-off Apr 2026).
- **East Facade (N. University St):** `sv_05_east_se_tower.jpg`, `sv_06_east_mid_entry.jpg`, `sv_07_east_mid_north.jpg`, `sv_08_east_ne_oblique.jpg`.
- **North Facade (3rd St) & NE/NW Corners:** `sv_09_ne_corner_oblique.jpg`, `sv_10_north_east_half.jpg`, `sv_11_north_center.jpg`, `sv_12_north_west_half.jpg`, `sv_13_nw_corner_oblique.jpg`.
- **West Facade (N. Russell St):** `sv_14_west_north_half.jpg`, `sv_15_west_mid_notch.jpg`, `sv_16_west_south_half.jpg`.

---

## 2. Key Architectural Findings vs. First-Pass Baseline

1. **Two-Phase Split-Level Massing (South Half vs. North Half):**
   - **South Half (`Y ≈ -45.5 .. +5.0`):** 5 total parking levels (L1 ground, L2, L3, L4, and **L5 open-air light-concrete roof deck** at `Z ≈ 12.30 m`, parapet `13.48 m`). Features **4 horizontal warm sand-beige precast concrete spandrel bands** divided by **full-height Purdue red-brown brick piers** with buff limestone pier caps.
   - **North Half (`Y ≈ +7.5 .. +45.2`):** 1 level taller (**5–6 split-level sloped decks**, open-air **dark charcoal-black elastomeric waterproofed roof deck** at `Z ≈ 13.85..15.10 m` matching `indiana_current_ortho_pgu.jpg` and the stepped upper NE deck silhouette in `sv_09` & `sv_13`!).
   - **Mid-Building Expansion Joint (`sv_07`, `sv_15`):** The East (`Y=+1.15..+7.76`) and West (`Y=+3.41..+10.03`) recessed notches in the 35-vertex GIS footprint are **solid full-height red-brown brick masonry walls/cores** linking the South and North garage phases.

2. **Iconic Facade Detailing:**
   - **Fluted-Frieze Precast Spandrels (South, East & West Facades):** Every horizontal sand-beige precast concrete spandrel carries a distinctive **recessed band of fine vertical flutes/ribs** along its upper ~25% edge (`sv_02`, `sv_03`, `sv_05`, `sv_14`).
   - **North Facade (3rd St) Raw Precast Concrete Structure (`sv_09..sv_12`):** Unlike the brick-clad South/East/West facades, the 61 m central North facade between the NE & NW brick stair towers features **exposed weathered buff-gray concrete structural columns (9 bays) and plain concrete spandrels** with a stepped upper East deck profile!
   - **Four Distinct Corner Vertical Circulation Towers:**
     - **SE & SW 45°-Rotated Glazed Brick Stair/Elevator Towers (`sv_01`, `sv_04`):** Project diagonally at 45° matching GIS vertices `v19..v22` and `v27..v30`; feature full-height dark-bronze glass curtain walls flanked by solid red-brown brick corner piers, raised rooftop penthouse crowns (`Z ≈ 16.5 m`), twin cantilevered dark-bronze entry canopies on the flanking ground faces, and low polygonal red-brick planter walls with buff limestone coping.
     - **NE & NW Projecting Solid Brick Stair Towers (`sv_09`, `sv_10`, `sv_12`, `sv_13`):** Tall solid rectangular red-brown brick shafts projecting north onto 3rd St (`v03..v06` NW and `v07..v10` NE), rising to `Z ≈ 17.6 m` cleanly above the roof deck.

3. **Verified Vehicular Entry/Exit Portals & Signage:**
   - **South (2nd St, central 2 bays, `sv_02`–`sv_03`):** `ENTER ↓ Clearance 7'-2"` (east-center bay) & `EXIT` (west-center bay) with hanging clearance bar.
   - **East (N. University St, north bay near 3rd St, `sv_08`):** `ENTER ↓ Clearance 7'-0"` directly into the North half.
   - **West (N. Russell St, north 2 bays near 3rd St, `sv_13`–`sv_14`):** `ENTER ↓ Clearance 7'-2"` (north bay) & `EXIT [Do Not Enter]` (south bay) separated by a central brick pier and curbed landscape island.

4. **Top Open-Air Parking Deck Layout (`indiana_current_ortho_pgu.jpg`):**
   - **South Light-Concrete Roof Deck:** 3 E-W parking bays with angled ~60° herringbone white stall striping, 2 concrete island barrier walls mounting twin-head dark-bronze parking-deck light poles, central N-S sloped ramp transfer, and SE/SW glazed stair-elevator penthouses.
   - **North Dark-Elastomeric Roof Deck:** 2 main E-W aisles split by a central N-S half-level ramp divider wall, angled white stalls, light poles, and NE/NW solid brick stair penthouses.

---

## 3. Second-Pass Interior & Technical Plan
- **Walkable Multi-Level Interior:** All 5 South decks + 5/6 North split-level decks linked by continuous sloped concrete ramps (`~6%` grade), ribbed double-tee concrete ceilings + deep inverted-T concrete girders, structural columns with painted yellow safety bases & level/zone signage (`LEVEL 1`–`LEVEL 5`), crisp angled white & blue ADA stall striping + concrete wheel stops + directional arrows, automated entry/exit ticket kiosks & striped barrier gate arms, glazed SE & SW elevator lobbies (twin brushed-stainless elevators, call buttons, directory plaques, terrazzo/sealed concrete floors) + switchback concrete stairwells (anti-slip nosings, continuous steel handrails & guardrails), and NE/NW enclosed brick stairwells.
- **100% Native Illumination & Portability:** Overhead garage linear LED strip luminaires + elevator lobby ceiling fixtures + stairwell sconces paired with invisible-to-camera/glossy/transmission Cycles `AREA` lights (`bad_lights: []`), 100% procedural PBR materials + pure-stdlib packed signage textures (`0` external files), and exact `0/0` true-2D SAT coplanar overlap verification.
