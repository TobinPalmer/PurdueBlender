# R216 — Purdue University Evans Scholars House (`massing_house_301841610_b6ad6ed`) — `revision_r01` Changelog

## Overview
Complete second-pass museum-grade architectural rebuild of **Purdue University Evans Scholars House** (**1001 Hilltop Drive, West Lafayette, IN 47906**, Purdue GIS `FID 631` `SOES`, `Extrution = 31 ft = 9.45 m`, OSM Way `301841610`, `local_coordinates: true`, exact GIS azimuth `THETA = -0.3805 rad = -21.801°`).

## Primary Evidence Corrections vs. R1 Massing Baseline
1. **True 2-Story Georgian/Colonial Brick Elevation (`Z_EAVE = 6.48 m`, `Z_RIDGE = 9.45 m`):** Upgraded from single-story `4.25 m` placeholder to full 2-story red-russet Flemish-bond brick with limestone water-table plinth, boxed white eave cornices, 6-over-6 white double-hung colonial windows, limestone sills/lintels, and dark Evans-green flanking shutters.
2. **Iconic East Classical Gable Portico (`+U`, facing Hilltop Drive):** Relocated portico from erroneous South parking side to its verified East street frontage, featuring limestone-capped raised porch & steps, red-brick corner piers, 4 classical white Tuscan columns, colonial balustrades, full white triangular gable pediment, and custom packed-RGBA **Round Evans Scholars Crest** (`Tex_ES_PedimentCrest`).
3. **Iconic White Louvered Cupola w/ Spun-Gold Dome & Brass Finial:** Relocated onto the verified **East cross-ridge (`u = +18.295, v = +1.05`)** with paneled base, louvered lantern core, cornice cap, spun-gold dome, and turned brass spire (`Z = 11.78 m`), plus 5 central-spine roof vent stacks.
4. **Tall NE Exterior Red-Brick Chimney (`u = +18.30, v = +11.97`):** Full stepped brick chimney with limestone shoulders, distinctive upper white stone medallion plaque, cap, and twin terracotta flue pots, directly backing the 1F NE Fireside Great Room fireplace.
5. **South Parking Facade (`-V`):** Curved barrel-vaulted dark Evans-green fabric entry awning over glazed double doors, flanked by carriage lanterns, concrete entry plaza, and 3 concrete parking walkways.
6. **North Golf-Course Rear (`+V`):** Long sloped dark Evans-green terrace awning over dual glazed French patio doors, raised NW concrete patio deck with white colonial railing, steps & iron bistro sets, plus 4 exterior HVAC condenser units along the NE rear wall.
7. **East Lawn Site Context:** Flagpole flying manifold US & Evans Green chapter flags, brick & limestone **"EVANS SCHOLARS / 1001 HILLTOP DRIVE"** monument sign (`Tex_ES_MonumentSign`), 8 white downspouts, and 12 layered botanical boxwood shrubs.

## Full Walkable 2-Story Collegiate Interior
- **1F (`Z = 0.36..3.36 m`):**
  - **East Formal Trophy Foyer:** Checkered marble inlay floor, Grand Oak Staircase ascending to 2F, circular marble console w/ floral urn, walnut & brass Caddie/Golf Trophy Display Case, framed chapter crest & composite (`Tex_ES_ArtCrest`, `Tex_ES_ArtComposite`) w/ brass sconces & chandelier.
  - **NE Fireside Great Room:** Limestone & firebrick fireplace backing the NE exterior chimney, grounded cast-iron grate w/ staggered logs & brass andirons, carved walnut mantel, Evans-green & camel club sofas, woven rug (`Tex_ES_RugWoven`), coffee table & stocked bookcases.
  - **SE Scholar Study Library:** 3 stocked walnut bookcases, 2 oak library tables seating 12 w/ green banker lamps & framed golf artwork (`Tex_ES_ArtGolf`).
  - **Central-East Formal Dining & Chapter Hall:** Wainscoted walls, 4 walnut banquet tables seating 32 w/ gold runners & centerpieces, marble buffet sideboard, walnut Chapter Lectern & 4 chandeliers.
  - **NW Commercial Chapter Kitchen:** Quarry-tile floor, subway-tile backsplash, twin stainless double-door reach-in refrigerators, 6-burner commercial gas range w/ overhead stainless exhaust hood, stainless base counters w/ **true carved recessed hollow 3-compartment stainless sink** & pre-rinse sprayer, central stainless/butcher-block prep island, and commercial coffee station.
  - **SW Game Lounge, South Mudroom & 1F Guest Powder Room:** Walnut & emerald-felt billiards table, TV viewing lounge, mudroom oak bench & mail-cubbies, and enclosed tiled 1F Powder Room w/ shaker vanity, **true carved recessed hollow porcelain sink**, mirror, sconces & porcelain toilet.
  - **West Wing 1F:** House Director's Suite (queen bed, nightstands, dresser/mirror, wardrobe, desk & enclosed tiled en-suite bath w/ carved hollow porcelain sink & toilet), West Egress Stairwell, and NW Chapter Laundry & Caddie Locker Room (4 beveled-drum front-load washers/dryers, bracketed detergent shelf w/ 6 sculpted jugs, marble folding table w/ rounded-fold towel stacks, and walnut caddie golf-bag locker cubbies).
- **2F (`Z = 3.64..6.32 m`):**
  - Guarded East & West stairwell overlook balustrades, sunlit Central Corridor & **2F Central Scholars' Study Lounge**, **11 fully furnished Scholars' Bedrooms (`Rm 201`–`Rm 212`, 13 beds)** with all furniture placed strictly against solid interior walls (`0` blocked glazing), and **2 Boutique Communal Spa Bathrooms (West NW & East NE)** each with a 3-sink shaker vanity featuring **3 carved recessed hollow porcelain sinks**, 3 privacy toilet stalls, 2 tiled walk-in showers (between frosted outer windows), and warm oak changing bench.
  - Continuous auto-generated crown molding & baseboards across all non-tiled 1F & 2F interior walls.

## Strict Verifier-Parity Fresh-Open Technical Audit (`metadata.json`)
- **Verified Asset:** `modular/buildings/massing_house_301841610_b6ad6ed.blend` (SHA-256 `0bc7e3c374e1c7644d98de643f76c95bc768cc4277919afc595861105eb2d1a2`)
- **Contract:** `Building_massing_house_301841610_b6ad6ed` · `Asset_massing_house_301841610_b6ad6ed` · `AssetRoot_massing_house_301841610_b6ad6ed` · `53` objects (`7` meshes = `96,024` verts / `73,937` polys, `45/45` invisible Cycles AREA lights, `0` stray/unparented/cameras/fonts/external libs, `6/6` packed RGBA textures)
- **Materials:** `61` total · **`0` flat 2-node shaders** · `59` bumped PBR materials
- **BVH/Plane-Bucketed SAT (`>= 0.1 cm²`):**
  - `4 mm`: **`diff = 0`, `cross = 0`, `same = 0`**
  - `6 mm`: **`diff = 0`, `cross = 0`, `same = 0`**
- **Closed-Shell Winding:** **`0 / 7,761` inverted**
- **Symmetric Surface-to-Surface Floating Audit:** **`0 / 4,355` @ `18 mm`** and **`0 / 4,355` @ `25 mm`**
- **Exterior Glazing Blockage:** **`0 / 312` blocked**
- **Right-Reading UV Mirror Audit:** **`0 / 21` mirrored**
- **Interior Containment:** **`0 / 67,692` outside / above roof / below slab**

## Honest Visual Self-Check Notes (for future `review_r01` / `r02` polish)
1. **Brick & Shingle Shader Coordinates:** `ES_RedBrick` / `ES_Firebrick` currently feed `Object` coordinates into `ShaderNodeTexBrick` (rendering vertical mortar lines on vertical walls); switching to `UV` coordinates + deepening the brick russet tone and darkening `ES_ShingleRoof` to charcoal grey will match the Bing Bird's Eye masonry/roof palette even more closely.
2. **1F House Director's Suite Door Clearance:** In `int_08_1f_director_suite.png`, the queen headboard (`u = -17.30, v = -8.82`) sits directly in front of the Director's En-Suite Bath south door (`u = -17.20, v = -7.74`); shifting either the bed West or the bath door onto the West bath partition (`u = -19.34`) will leave both completely unobstructed.
3. **Tabletop Floral Urns:** Replace the single-sphere urn foliage in the Foyer console & Dining centerpieces with multi-cluster leaf sprigs.
4. **2F East Spa Bath Camera Framing:** `int_14_2f_east_spa_bath_showers.png` camera (`u = 16.2, v = 5.2`) was partially behind the stall partition edge — shift camera to `(18.4, 9.8)` looking SE toward showers & vanity.
