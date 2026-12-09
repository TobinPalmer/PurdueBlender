# Rank 121: FUSE (`720 Northwestern Ave`) — Second-Pass `revision_r01` Changelog

- **Building:** FUSE Apartments & Retail (`720 Northwestern Avenue`, West Lafayette, IN 47906; OSM Way `256639574`)
- **Architect / Program:** Shepley Bulfinch / CA Ventures (2014–2015, ~420,000 sq ft, 489 beds; 7 levels: B2, B1, L1 Commercial/Leasing/Fitness Podium, L2–L5 Residential Floors surrounding dual parallel N-S interior courtyards)
- **Asset:** `modular/buildings/massing_fuse_39cf4b5.blend`
- **Verified SHA-256:** `92ac0650d276171b6a45a74d9f3e80ec673bdb26d719a8fa10009883c051de7d`
- **Reopened Strict Technical Audit (`inspection.json`):**
  - Exact manifest contract preserved: `Scene = Building_massing_fuse_39cf4b5`, `Collection = Asset_massing_fuse_39cf4b5`, identity campus world space centered `(-65.8130, 602.6474)` rotated `+0.6145°` CCW, bounds `[-109.2951, 558.9332, -6.5400]` to `[-22.1376, 644.2787, 24.6500]` (`87.16 × 85.35 × 31.19 m`).
  - Objects: `71` (`6` procedural PBR meshes: `103,992` verts / `68,422` faces; `65` native invisible Cycles `AREA` lights, `0 / 65` bad visible lights).
  - Hygiene: `0` stray objects, `0` cameras, `0` font objects (replaced legacy first-pass `FONT` signs with self-contained packed RGBA mesh signage!), `61` procedural PBR materials, `10` self-contained packed RGBA textures, `0` external images/libraries.
  - Strict Geometry Gate (`<= 6.2 mm` exact center-referenced 2D-clipped polygon SAT across ALL inter-object & intra-object faces): **`sat_diff_material_overlaps: 0`**, **`sat_same_material_overlaps: 0`**, **`blocked_ext_glass_count: 0 / 2,538`**.

---

## Complete Second-Pass Rebuild Highlights (1:1 to `esri_z20`, `2018 3DEP LiDAR`, `Archilovers`, & 14 March 2026 GSV Views)

1. **Corrected Massing, Dual Courtyards & True LiDAR Roof Heights:**
   - Replaced the inaccurate first-pass `16.0 m` single-courtyard box with the true **5-story (`19.20 m` roof / `20.05 m` parapet) figure-8 courtyard block** matching Indiana 2018 3DEP LiDAR (`in2018_29951885_12_ndhm.tif`) and Esri z20 aerials.
   - Built **dual parallel N-S interior courtyards** separated by a full-height central N-S residential bar:
     - **West Mechanical/Service Courtyard (`Z = 5.75 m`):** Twin white-roofed louvered RTU enclosures rising to `9.02 m` (matching LiDAR `8.85–9.05 m`).
     - **East Landscaped Resident Amenity Courtyard (`Z = 5.75 m`):** Stone pavers, artificial turf lawns, cedar-and-dark-steel pergola cabana w/ outdoor sofa & coffee table, circular stone fire pit w/ glowing ember bed & 4 lounge chairs, North banquette lounge, and boxwood planters.
   - Added the **SE Rooftop Mechanical / Elevator Penthouse (`Z = 19.20..24.65 m`)** matching LiDAR `24.69–24.74 m` and Esri z20.
2. **Iconic SW Silver `FUSE` Corner Tower & Authentic 4-Facade Architecture (`sv_01..sv_14`, `official_01`):**
   - Moved `FUSE` branding from the incorrect first-pass SE corner to the true **SW Corner (`Northwestern Ave & Evergreen St`)**: projecting 5-story silver-white Alucobond tower rising to `21.10 m`, wraparound L2–L5 corner glazing, recessed glazed corner retail entry, and twin packed orange-wireframe-cube + charcoal `FUSE` crown signs on BOTH West & South faces.
   - Built all **13 OSM-verified perimeter vertical recessed slots** clad in dark-brown fiber-cement w/ horizontal slot windows, L5 tan inset bands, and white L1 fascia headers.
   - Modeled authentic **L2–L4 dark red-brown brick bays** w/ full-height vertical white metal panel window ribbons & staggered 3-part wide picture + narrow slit windows, topped by the **full-perimeter L5 light silver-gray metal-panel attic story** w/ dark-bronze parapet coping.
   - Ground-floor commercial podium (`0.00..5.75 m`) photo-matched around all 4 streets: NW recessed `♥ CVS pharmacy` colonnade on cylindrical concrete column, West `UNIVERSITY BOOK STORE` gold fascia & `720 Northwestern` doors, South `SUBWAY` & `JIMMY JOHN'S` storefronts + recessed SE resident entry vestibule + glazed SE Fitness Center corner, North glazed FUSE Leasing Lobby/Clubhouse + `RESIDENTIAL PARKING` underground ramp w/ yellow bollards & twin roll-up doors, and East split-face tan CMU w/ stainless green-wall cable trellises, `Exit Only` ramp, `RETAIL PARKING` sectional door & utility transformers.
3. **Complete 7-Level Walkable Furnished Interior (`B2, B1, L1, L2, L3, L4, L5`):**
   - **B2 & B1 Below-Grade Heated Parking Garage:** Retaining walls, concrete decks, column grid, painted white parking stalls, sloped concrete drive ramps down from North `RESIDENTIAL PARKING` portal.
   - **L1 Leasing Lobby, Clubhouse, 24-Hr Fitness Center & Retail:** Walnut/quartz leasing desk w/ orange accent & backlit `FUSE` plaque on slatted walnut wall, leather/teal sofa lounge, billiards table, projector wall, study tables; SE 24-Hr Fitness Center w/ 5 commercial treadmills, 4 spin bikes, dumbbell rack, weight benches & wall mirror; furnished CVS Pharmacy, University Book Store, Subway, Jimmy John's & SW Cafe visible cleanly through storefronts.
   - **L2–L5 Residential Floors & Showcase Apartment Suites:** Figure-8 double-loaded carpeted corridors w/ walnut baseboards, cased unit doors, dual stainless elevator lobbies & 2 full-height enclosed switchback stairwells (`B2 <-> L5`); 2F Courtyard Study Lounge; 20+ furnished showcase student apartment suites (including the 5F SW Silver-Tower Panoramic Corner Suite) w/ sectional sofas, TVs, quartz kitchen islands & bar stools, stainless refrigerators, grounded queen beds, desks, and en-suite tiled bathrooms w/ true 3D hollow recessed porcelain vanity basins, mirrors, toilets & walk-in glass showers.
