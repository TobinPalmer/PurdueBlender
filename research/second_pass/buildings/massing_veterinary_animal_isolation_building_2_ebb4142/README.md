# Second-Pass Architectural Dossier — Veterinary Animal Isolation Building 2 (VA2, R155)

- **Asset ID:** `massing_veterinary_animal_isolation_building_2_ebb4142`
- **Official Building Name:** Veterinary Animal Isolation Building 2 (`VA2`, Building #1259)
- **Address:** 400 S. University Street, West Lafayette, IN 47907 (Purdue College of Veterinary Medicine precinct, between VA1 to the north and VPTH/ADDL to the south)
- **Year Built:** 1958 (Purdue GIS `BUILT: -363052800000` -> July 1958)
- **Placement Contract:**
  - Scene: `Building_massing_veterinary_animal_isolation_building_2_ebb4142`
  - Collection: `Asset_massing_veterinary_animal_isolation_building_2_ebb4142`
  - Root: `AssetRoot_massing_veterinary_animal_isolation_building_2_ebb4142` at `(0, 0, 0)`
  - Coordinate Frame: **Asset-local coordinates** anchored at GIS footprint bbox center `ANCHOR_XY = (-201.17001685170442, -948.4519000771968)` (preserving exact integration with `Placement_massing_veterinary_animal_isolation_building_2_ebb4142` in `purdue_campus_master.blend`).

## Primary Verified Evidence Sources

1. **Purdue GIS Footprint (`audit/veterinary_animal_isolation_building_2/sources/purdue_va2_fid942.geojson`, FID 942):**
   - Exact 12-vertex symmetric footprint: `12.894 m` E-W × `38.098 m` N-S (`42.3 ft × 125.0 ft`), axis rotated `-1.265°` from true N-S.
   - Features two symmetric recessed center end alcoves (`5.686 m` wide × `0.559 m` deep) flanked by projecting `3.604 m` corner bays at both North and South ends.
   - GIS `Extrution = 15` (15 ft ≈ 4.57 m base cornice; with full 2F HVAC interstitial + parapet, total parapet height is `5.55 m` / roof deck `5.25 m`, consistent with aerial shadow ratios vs. adjacent 3-story VPTH).
2. **Purdue Office of Emergency Preparedness Building Emergency Plan (`audit/veterinary_animal_isolation_building_2/sources/purdue_va2_emergency_plan_2026-10-26.html`, rev. 2026-08-24):**
   - Confirms VA2 at 400 S. University Street is a **two-floor** building with **no basement**.
   - Main occupied Level 1 houses research and teaching animals (both infectious and non-infectious), specifically **poultry, rodents, swine, and small ruminants**.
   - **Level 2 is a full interstitial mechanical space housing the HVAC system** (air handling units, HEPA filtration, supply/exhaust ductwork).
   - Designates an **end-of-building bathroom** as the severe weather shelter-in-place space.
3. **High-Resolution Aerial Imagery (`audit/veterinary_animal_isolation_building_2/sources/esri_world_imagery_va2_2026-10-26.jpg`):**
   - Clearly shows the long N-S flat roof with a **dark weathered EPDM central membrane** (`~9.8 m` wide) framed by **pale-gray outer roof-edge concrete/metal aprons** (`~1.5 m` wide along East & West edges), a **NW corner rooftop HVAC condensing unit**, a centerline row of **exhaust stacks & vents**, East-side paved staff parking lot, and recessed North/South end alcoves.

## Second-Pass Architectural Program

- **Exterior (1958 Purdue Veterinary Medicine Institutional Vernacular):**
  - Running-bond russet-red Purdue institutional brick over an Indiana limestone/concrete water-table plinth (`Z = 0.00..0.42 m`) and limestone belt course (`Z = 3.40..3.54 m`), topped by a crisp 2nd-floor vertical ribbed architectural pewter metal mechanical frieze (`Z = 3.54..5.25 m`) with recessed dark-bronze HEPA louver banks, limestone coping cap (`Z = 5.55 m`), high-level clerestory safety glazing (`Backfacing`/Fresnel sky-reflective + `Is Shadow Ray` bypass), recessed North receiving alcove & South staff entry alcove with steel canopies, East staff entry ramp/stoop w/ ADA rails & bollards, NW rooftop HVAC condensing unit, exhaust stacks, roof hatch, downspouts, and clean perimeter site concrete apron w/ foundation evergreen plantings.
- **Interior — Level 1 Occupied Biosafety Isolation Floor (`Z = 0.00..3.28 m`):**
  - South Staff Entry Vestibule, Biosecurity Gowning/Shower Airlock (step-over bench, lockers, PPE, scrub sink, decon shower), and Designated Shelter-in-Place Staff Restroom (reinforced masonry walls, sculpted toilet, ADA grab bars, vanity/mirror).
  - Central Clean/Containment Corridor with speckled epoxy floor, yellow biosecurity striping, stainless wall bumper rails, cased vision-lite isolation doors w/ Magnehelic pressure gauges, `< EXIT >` signs, and mobile supply cart.
  - 6 Specialized Isolation & Support Suites: `ISO 101` Poultry Negative-Pressure Isolators, `ISO 102` Rodent IVC Racks & Class II Biosafety Cabinet, `ISO 103` Swine Galvanized Washdown Pens, `ISO 104` Veterinary Prep/Exam & Diagnostic Lab, `ISO 105` Small Ruminant Isolation Pens, `ISO 106` Pass-Through Autoclave & Cage-Wash Room.
  - North Biosecurity Receiving Airlock (floor scale, hose reel), Feed/Bedding Storage Room, and Clinician BAS Monitoring Office + enclosed steel access stair to Level 2 Interstitial.
- **Interior — Level 2 Walkable HVAC Interstitial Space (`Z = 3.55..5.20 m`):**
  - Full walkable mechanical interstitial deck with central galvanized catwalk & safety-yellow handrails, twin Air Handling Units (AHUs), Bag-In/Bag-Out (BIBO) HEPA filter housings, insulated supply/exhaust main trunk ducts & vertical room branch drops, color-coded chilled/hot water piping, roof bar-joists, and bright native invisible Cycles AREA lighting.
