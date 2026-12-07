# Revision r01 Changelog — Seng-Liang Wang Hall (WANG)

- **Building ID:** `massing_wang_hall_wang_0dac5ab` (Rank 35, 516 Northwestern Avenue, West Lafayette, IN)
- **Asset Path:** `modular/buildings/massing_wang_hall_wang_0dac5ab.blend`
- **Asset SHA-256:** `dfa9e6a8e7b4b35fb3a251aafa844dea2cf76a4d81c72cda08e9a869ed376021`
- **Scene / Exported Collection:** `Building_massing_wang_hall_wang_0dac5ab` / `Asset_massing_wang_hall_wang_0dac5ab`
- **Objects:** `106` total (`85` procedural PBR mesh objects + `21` invisible-to-camera calibrated native Cycles area lights; `0` leaked objects outside collection)
- **Portability:** `1` packed procedural texture (`WANG_Mondrian_Tile_Tex`), `0` unpacked external images, `0` linked external libraries
- **Verified Local Bounds (`local_coordinates: true`, centered on `manifest.json` origin `[98.2955, 339.9101]`):**
  - `bounds_min`: `[-46.6833, -49.9616, 0.0000]` m
  - `bounds_max`: `[46.7867, 50.0287, 25.2300]` m
  - `size_m`: `[93.4701, 99.9903, 25.2300]` m (aligned strictly to the 17-vertex OSM way `301932787` footprint along `UX, UY = 0.637036, -0.770834`)
- **Builder Script:** `modular/buildings/build_massing_wang_hall_wang_0dac5ab_second_pass.py`
- **Review Renderer:** `audit/massing_wang_hall_wang_0dac5ab/second_pass/render_wang_review.py`
- **Baseline Backup:** `audit/massing_wang_hall_wang_0dac5ab/second_pass/baseline/massing_wang_hall_wang_0dac5ab_baseline.blend` (SHA-256 `7c0d3ad6e3399125067a4bb4fec86deee6972b10699f9d95bdce9ae3f11d7cea`)
- **Source Index:** `audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/source_index.json` (20 verified built photos, official floor plans, aerials, and GIS/OSM references)

## Exterior Upgrades (Baseline -> r01)
1. **Verified Massing & Facade Bay Rhythm (`cso_wang_photo_01.jpg`, `purdue_wang_dedication_2014.jpg`, `cso_wang_photo_08.jpg`):**
   - Replaced flat baseline massing with accurate 4-story Purdue red-brown brick wings over a pale limestone ground-level arcade (`L1` storefront bays, paired `L2+L3` double-height ribbon glazing with dark mullions & limestone center piers, punched `L4` paired windows, pale limestone sills/lintels/parapet coping).
   - Exact verified bay counts: `4` NW end bays, `6` NW + recessed 4-story glass hyphen + projecting 3-bay Central Atrium pavilion + recessed hyphen + `6` SE bays on the SW Northwestern Ave front, `2` brick bays + 4-story clear-glass corner stairwell + tall panelized silver-grey metal tower on the SE end, and `6` NW + NE Atrium pavilion + `5` SE + service receiving double doors on the NE rear parking elevation.
2. **Central Atrium Pavilion & Canopy:**
   - Full 4-story vertical curtain-wall pavilion topped by a smooth curved silver-aluminum barrel vault (`19.45 m` apex) with standing-seam lunette ribs, recessed glass hyphens on both sides, wide champagne-aluminum SW/NE entry canopies with pale limestone support columns, and 3D brushed-white `Seng-Liang Wang Hall` fascia lettering plus ground-level PEFCU & Bookstore storefront signage.
3. **SE Metal Tower, Corner Glass Stairwell & Purdue XTRRA Weather Radome:**
   - Panelized brushed-silver metal tower rising to `20.40 m` with recessed dark vertical glazed slit & silver mullions, lower SE service canopy, transparent 4-story corner stairwell revealing the continuous internal switchback staircase, and silky-smooth welded spherical white **Purdue XTRRA** weather radar dome on its dark steel collar (`25.23 m` apex).
4. **Rooftop Mechanical Penthouses:**
   - Twin silver-panelized rooftop mechanical screen enclosures (`19.10 m`) with dark rooftop exhaust units on the white TPO roof deck, matching Esri/Google aerials and `cso_wang_photo_08.jpg`.

## Interior Upgrades (Full 4-Story Walkable Interior, 100% Native Lighting)
1. **4-Story Central Barrel-Vaulted Atrium (`int_atrium_4story.png`):**
   - Full-height open lobby with smooth barrel-vaulted ceiling + curved ribs & linear lights, 3 NE pedestrian skybridges (L2–L4), frameless glass balcony guardrails on both NW and SE overlooks, warm oak vertical accent slats flanking the south piers, circular stone-topped welcome desk, bistro café tables/chairs, and double elevator core.
2. **Level 1 Retail & ECE Power/Machines Labs (`plan_L1_cutaway.png`, `int_L1_ece_power_labs.png`):**
   - NW ground-level PEFCU Credit Union (teller counter & lounge seating), Bookstore (oak shelving aisles), and Coffee Shop (bar counter & bistro tables); SE ECE Power Electronics / Machines / Energy / Vehicle Labs with oscilloscope test consoles (silver faceplates, waveform screens, green LEDs), grounded dual monitors, ergonomic lab chairs, overhead silver cable trays, Grad work bays, conference room, restrooms, and 4 continuous switchback staircases.
3. **Level 2 Signature Spaces (`plan_L2_cutaway.png`, `cso_wang_photo_02..07.jpg`):**
   - **Open Research Neighborhoods (`int_L2_open_neighborhood.png`):** Continuous grey carpet tile, modular white bench desks with frosted-mint privacy dividers & monitors, royal-blue 5-star ergonomic chairs (connected backrest spines), chartreuse window lounge armchairs, and glass-fronted faculty offices.
   - **MediaScape Collaboration Alcove (`int_L2_mediascape_alcove.png`):** Round table, grounded dual-screen monitor board, 6 orange-seated footring swivel stools, and adjacent red-cube modular shelving unit.
   - **Signature Red-Soffit Graduate Commons Kitchenette (`int_L2_red_soffit_kitchenette.png`):** Red dropped ceiling soffit with linear LEDs & 4 white pendants, packed procedural Mondrian colored tile backsplash (`WANG_Mondrian_Tile_Tex`), granite waterfall island bar with 7 white barstools, stainless steel fridge & microwave.
   - **Purdue Engineering Professional Education Corridor (`int_L2_prof_ed_corridor.png`):** Navy accent feature wall with white decorative relief circles, warm oak plaque with 3D brushed silver `PURDUE ENGINEERING / PROFESSIONAL EDUCATION` lettering, and white framed corridor displays.
   - **Active-Learning Seminar Classroom (`int_L2_seminar_classroom.png`):** 4 rows of long white seminar tables, ergonomic chairs, warm oak chair rail, and dual wall-mounted displays.
4. **Level 3 & Level 4 Research & Makerspace (`plan_L3_cutaway.png`, `plan_L4_cutaway.png`, `int_L3_ideas_makerspace.png`):**
   - **IDEAS Fabrication Makerspace (`int_L3_ideas_makerspace.png`):** Signature lime-green accent wall, epoxy perimeter counter with grounded CAD monitors & 3D printer, white upper cabinet, twin butcher-block oak workbenches over grey rolling tool chests with silver drawer pulls, orange ergonomic chairs, and overhead orange drop-down cord reels; adjacent dark-lined RF Anechoic Chamber, L3/L4 open research neighborhoods, glass-walled faculty offices, lounges, and L4 second red-soffit kitchenette.

## Pre-Handoff Self-Audit Polish Completed in r01
- Deepened brick color/contrast to match `cso_wang_photo_01.jpg` & `purdue_wang_dedication_2014.jpg`.
- Welded pure smooth curved solids (`XTRRA` radome sphere & Atrium barrel vault) to eliminate polygon faceting.
- Added white interior drywall liners on SE metal tower inner face and Atrium hyphen cheek walls; added monolithic white sloped soffits on all switchback stairs; clamped stair stringers to `z >= 0.002` (`bounds_min.z == 0.0000`).
- Grounded MediaScape display column & L3 CAD monitors; connected all ergonomic chair backrest spines; widened Prof Ed corridor (`V=22.0..23.6`) with unobstructed camera sightline.
