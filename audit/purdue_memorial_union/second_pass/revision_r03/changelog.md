# Purdue Memorial Union (`purdue_memorial_union`) — Second-Pass Revision `r03` Changelog

- **Building ID:** `purdue_memorial_union` (Rank 13, Purdue GIS FID 644)
- **Asset Path:** `modular/buildings/purdue_memorial_union.blend`
- **Asset SHA-256:** `6f342df15ff5d0ab40af64dd20a6fd61cd372645a95156be31ed005f9e062aef`
- **Scene / Collection / Root:** `Building_purdue_memorial_union` / `Asset_purdue_memorial_union` / `AssetRoot_purdue_memorial_union` at `(0, 0, 0)`
- **Mesh & Portability Audit (`verify_r03.json`):**
  - Objects in collection: `169` (`124` meshes + `44` balanced native Cycles lights w/ `visible_camera=False`, `visible_glossy=False` + `1` root empty)
  - Objects outside collection: `0`, cameras: `0`, curve/font datablocks: `0`, external libraries: `0`, images: `0`
  - Geometry: `199,218` verts, `151,883` faces
  - Bounds (m): `[-41.75, -48.60, -0.20]` to `[60.45, 62.82, 20.88]`
  - GIS FID 644 alignment: `gis_mean_dist_m = 0.128 m` (down from `0.920 m`), `gis_max_dist_m = 2.344 m` (down from `7.683 m`) across all 263 GIS vertices
  - Same-facing different-material coplanar Z-fighting overlaps: **`0`** (down from `504` in `r02`!)

## Every Finding from `review_r02` Resolved

### Exterior (Target 10.0 / 10.0)
1. **Watertight Envelope & Zero Black Corner Slits:**
   - Sealed the full-height inner East Courtyard open corner hole by extending the courtyard north wall continuously to `x=20.66` and trimming the Ground Floor interior slab strictly inside all courtyard step-backs.
   - Sealed the full-height SW 4-bay-to-South-Central-Gable open hole with watertight stepped side returns, closed the South Tower lower West brick corner down to the 4-bay roof (`z=9.05..12.45`), and added flush outer masonry corner closures across the Grant St, West Tower, and Courtyard corners.
   - Rebuilt all exterior walls as clean 2-layer assemblies (`WT_OUT=0.34 m` outer masonry + `0.02 m` cavity + `WT_IN=0.08 m` interior oak/plaster linings) with `EPS=0.018 m` trim clearances -> **`0` coplanar Z-fighting overlaps**.
2. **Authentic Roof Silhouette & GIS FID 644 Footprint:**
   - Removed the broken NW white roof wedge and closed the NW roof valley with a matching red-brick gable wall meeting the North Ballroom slate roof cleanly.
   - Replaced the two floating central slate strips with authentic U-shaped pitched charcoal slate ballroom roofs, a dark-bordered west recessed lightwell court, and a central pyramidal skylight monitor (`aerial_world_imagery.png`), sealing all gable valleys with dark membrane and lowering the north Great Hall ceiling bulkhead cleanly below `Z_ROOF`.
   - Added the GIS FID 644 East Courtyard Service Pavilion (`x=21.40..26.95, y=24.33..30.53`), Courtyard Bay (`x=21.40..23.59, y=33.35..35.79`), and NE Loading Dock / Service Stair Tower (`x=16.83..18.35, y=54.35..59.55`), dropping mean GIS boundary error to `0.128 m`.
3. **South Entrance Tower Signature Architecture (`purdue_2025_RJR6756-1.jpg`, `dd_02.jpg`):**
   - Sculpted paired Collegiate Gothic figurative limestone relief niches (recessed arched niches, foliate canopy hoods, robed standing figures with shoulders/folded arms/sculpted heads).
   - Built stepped brick corner piers/quoins, thin horizontal upper limestone stringcourses, and carved crenellated limestone crown finials.
   - Added curved upswept Gothic cusped tracery on both the portal fanlight and upper 5-light arched Room 320 window, clamped the portal arch strictly within the limestone pylons, and sized the middle 2-tier 5-light Great Hall window behind the tall vertical-ribbed carved limestone parapet screen.
   - Upgraded twin 5-globe streetlamps to fluted dark cast-iron pedestals/columns with 4 separated scrolled arms + side globes and 1 larger crown globe.
4. **East Terrace & Southwest Terrace Refinements (`rea_main.jpg`, `purdue_Purdue_32.jpg`):**
   - Added Pond & Pond cream Gothic cusped tracery on all F1 arched windows, grouped 3-part double-hung cream sashes on F2 windows, and masonry spandrel corner fills above arch shoulders.
   - Upgraded SW vine pergola to slender dark-charcoal steel posts wrapped in organic trailing foliage clusters, and added stepped limestone terrace seat walls and central 5-step terrace stairs on both East and West terraces.

### Interior (Target 10.0 / 10.0)
5. **Architectural Staircases, Cut Ceilings & Pierced Art Deco Railings (`dd_05.jpg`):**
   - Built `sloped_beam()` continuous sloped oak stringers, solid stone/oak treads, vertical iron balusters, newel posts, and continuous sloped bronze handrails on every flight (Grand Double Staircase G→M→F1→F2, West Hail Purdue Stair G→F1→F2, and SE Degas Stair G→F1→F2 — shifted cleanly inside the East Terrace wing).
   - Cut explicit stairwell openings through F1 and F2 floor slabs above every staircase, framed with pierced Art Deco bronze & gold diamond mezzanine guardrails across Great Hall, Grand Stair Atrium, West Stairwell, and F2 Degas Corridor.
6. **Zero Raw Exterior Brick Inside Rooms (`dd_03.jpg`):**
   - Lined every exterior wall interior with quarter-sawn oak wainscoting (`1.45–2.10 m`), warm plaster upper walls, smooth 4-sided painted window reveals & oak sills, and interior corner closure pilasters across Great Hall, North & South Ballrooms, East & West Main Lounges, 8Eleven Bistro, F2 Degas Corridor, Anniversary Drawing Room, Ground Fireside, and F3 Tower Room 320.
   - Dressed the Great Hall East blind arch in Indiana limestone with paneled quarter-sawn oak double vestibule doors and brass pulls; made Great Hall 100% symmetrical with a watertight walnut ceiling-step bulkhead.
7. **Signature Landmarks & Sculpted Furnishings:**
   - **Ground Stained Glass Landing (`workshop_02.jpg`):** True arched multi-colored leaded stained-glass panes strictly clipped inside the limestone arch with central gold rose medallion, plus 3D carved bronze `"PURDUE UNIVERSITY"` and `"FOUNDED 1869"` lettering on the limestone base/frieze.
   - **Great Hall (`dd_01.jpg`):** Detailed walnut hanging clock with cream dials, bronze bezels, 12 gold hour ticks & hands; angled bronze poles with multi-fold draped US & Indiana flags + gold fringe; detailed 16-building Purdue Campus Scale Model in a walnut & low-iron glass vitrine; bronze busts & curved oak welcome desk.
   - **Recessed 3D Fireplaces:** True recessed dark-brick fireboxes, raised limestone hearths, wrought-iron andirons/grates, stacked logs, glowing embers & warm hearth lights in Fireside Lounge (with `"HAMMER DOWN"` gold mantle plaque) and East/West Main Lounges.
   - **8Eleven Bistro & Boiler Bar:** Fluted walnut & dark marble bar counter with brass footrail, 9 leather barstools, warm globe pendants, and an illuminated 3-bay mirrored back-bar stocked with 45 colored glass liquor bottles across 3 lit oak shelves (and cleared the stray pier from the dining floor).
   - **Sculpted Furniture:** Slim 4 cm-back curved walnut/oak chairs, tapered-leg leather/navy sofas with proper horizontal backrest pillows, smooth 24-segment pleated linen banquet tables with gold chargers & glowing centerpieces, and sculpted bronze dancer statues in F2 Degas Gallery.
8. **Complete Walkable Ground NW Wing, Marketplace, Materials & Balanced Native Lighting:**
   - Fully partitioned, framed with oak/glass doors, furnished, and brightly illuminated the Ground NW Wing (Meeting Rooms G077, G083, G085, NW Lounge, Corridor) and Rack & Roll (10 hardwood bowling lanes with pins/gutters/headers + 4 billiard tables).
   - Populated Atlas Family Marketplace with 7 detailed food stall storefronts (dark marble counters, sneeze guards, dark menu boards, warm pendants), suspended slatted oak ceiling baffles, paneled oak terrace columns with dark marble plinths, communal high-top counters, and a brightly illuminated Hail Purdue Stage with walnut/gold chevron acoustic slat wall & overhead spotlight rig.
   - Upgraded floors to honed checkered-border terrazzo (`rough=0.44`) and warm hardwood oak planks (`rough=0.45`) in both ballrooms and Room 320, lit by 44 balanced native Cycles lights (`visible_camera=False`, `visible_glossy=False`) eliminating both dark voids and blown-out hotspots.
