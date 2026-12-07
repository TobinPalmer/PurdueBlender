# Revision `r01` Changelog — Purdue Hillel Foundation (`massing_hillel_36d2ba1`)

**Asset:** `modular/buildings/massing_hillel_36d2ba1.blend`  
**SHA-256:** `02fa375713f9d550f1c4f4eec89e22a94e180b4a4c0a5c6e3af012c3fc4cadfa`  
**Builder:** `modular/buildings/build_massing_hillel_36d2ba1_second_pass.py`  
**Scene / Collection / Root:** `Building_massing_hillel_36d2ba1` / `Asset_massing_hillel_36d2ba1` / `AssetRoot_massing_hillel_36d2ba1` (identity at `(0,0,0)` in campus world space)

## Strict Reopened Verification (`verify_r01.json`)
- **Objects:** `83` (`25` procedural PBR mesh objects + `57` invisible native Cycles architectural lights + `1` root empty), `0` stray objects outside collection, `0` cameras, `0` external images/libraries.
- **Geometry:** `61,160` vertices, `52,635` polygons.
- **Exact Campus World Bounds (GIS FID 803 12-vertex footprint):**
  - `X: [-338.037, -305.160]` m (span `32.877` m incl. roof eaves)
  - `Y: [-342.591, -315.488]` m (span `27.103` m incl. roof eaves & lawn sign)
  - `Z: [-3.120, 5.420]` m (walkable lower level + single-storey 1951 Mid-Century shell + limestone chimney)
- **Hygiene & Portability:**
  - `same_facing_zfighting_total`: **`0`**
  - `blocked_glass_count`: **`0 / 101`** single-sheet transparent glass quads
  - `bad_lights`: **`0`** (all `57` native architectural lights have `visible_camera=False`, `visible_glossy=False`, each paired directly with physical ceiling troffers/downlights/lamps/hearth/Ark fixtures)

## Verified Exterior (9 renders under `renders_exterior/`)
- Grounded in `purdue_hillel_exterior_photo_newsletter_spring_2022.png`, `purdue_hillel_spring_2022_page-05.png`, `nl2023_imgs/p01_02.jpg`, `esri_z19_hillel_roof.png`, and 2019 Tippecanoe V101 / BZA-2010 records (resolving the prior Street View misidentification of the adjacent red-brick LDS Institute on Lots 6–7; documented in `research/second_pass/buildings/massing_hillel_36d2ba1/ARCHITECTURAL_SYNTHESIS.md`).
- Split-face coursed warm-buff Indiana limestone walls matching exact 12-vertex GIS FID 803 geometry; South W State St elevation with two 4-bay crisp white-framed tall window groups flanking the cedar-brown coffered wood feature wall under an open-beam cantilevered cedar wood pergola; freestanding matte-black **"Hillel / Purdue University"** double-sided lawn sign; deeply recessed limestone main entry porch with paired bronze trellis posts, twin exterior spotlights, soffit downlight, brass Mezuzah, dark walnut double doors w/ vision lites & glazed transom; prominent limestone sign pier with 3D beveled pewter **"B'NAI B'RITH / HILLEL / FOUNDATION"** lettering; projecting SE 4×4 wraparound glass corner under broad cantilevered pale roof eave; rooftop coursed Indiana limestone fireplace chimney, stepped NW kitchen wing roof, stainless kosher kitchen exhaust fans, and galvanized rooftop ductwork matching `esri_z19_hillel_roof.png`.

## Verified Complete 2-Level Walkable Interior (15 room views + 2 bisected cutaway plans under `renders_interior/`)
- **Level 1 Main Floor (`Z = 0.22..3.48 m`):**
  - **Entry Foyer & Gallery Corridor:** 1951 speckled terrazzo floor, brass Tree-of-Life donor plaque wall, welcome console, open sightlines to Sanctuary & Fireside Lounge.
  - **West-South Sanctuary & Shabbat Social Hall (`purduehillel_org_hero.jpg`, `crop_hall_2023.jpg`, Spring 2022 p. 7):** Golden-oak paneled Mizrach Bimah & recessed Aron HaKodesh with parted doors revealing 3 velvet-mantled Torah scrolls & brass finials, backlit jewel-tone stained-glass Star of David, glowing amber Ner Tamid, oak reading lectern, American & Israeli flags, oak pews w/ burnt-orange cushions, long white-clothed Shabbat dining tables w/ challah & brass candlesticks, and 9-branch brass Hanukkiyah on the south sill.
  - **Southeast Fireside Student Lounge, Judaica Library & Perpetual Coffee Bar (`crop_int_2022.png`, Spring 2022 p. 4/8/9):** Floor-to-ceiling coursed Indiana limestone fireplace directly beneath the exterior chimney with floating golden-oak mantel & glowing hearth, iconic Mid-Century burnt-orange sofas & brown armchairs, study/event tables, open-front golden-oak Judaica library bookcases packed with varied colorful books, and walnut-doored perpetual coffee/tea/bagel bar.
  - **Northwest Dual Kosher Kitchen (Meat & Dairy Separation per 2019 BZA Minutes) + NW Dry-Goods Pantry:** Commercial quarry-tile floor, color-coded Blue Dairy & Red Meat zones with 6-burner ranges, stainless exhaust hoods, double/triple sinks w/ gooseneck faucets, commercial stainless refrigerators, central stainless prep island, serving pass-through to Sanctuary, and stocked NW pantry racks.
  - **North Rear Parking Vestibule, ADA Men's & Women's Restrooms, Executive Director & Rabbi Offices, JLF Conference Room, and U-Shaped Architectural Stairwell** (terrazzo treads, dark anti-slip nosings, continuous sloped golden-oak handrails & steel balusters).
- **Lower Level Basement (`Z = -2.88..-0.18 m`):**
  - Walkable **Student Rec & Movie Lounge ("The Hillel Den")** (grounded burnt-orange sectional on walnut plinth over blue rug, 75" wall TV + console, regulation ping-pong table, 3 study carrels w/ chairs), **Music/Choir Rehearsal Room** (upright piano w/ keys & 4-legged bench, acoustic oak slats, 4-legged rehearsal chairs), **Kosher Bulk & Passover Dishware Vault** (color-coded Dairy/Passover/Meat racks with full stainless vertical uprights), **Hillel Archives & Laundry Room**, **Lower Men's & Women's Restrooms**, and **Mechanical/Boiler Room** (twin hydronic boilers, galvanized AHU & ductwork, hot-water tank).
