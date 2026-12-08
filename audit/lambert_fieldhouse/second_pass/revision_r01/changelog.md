# Ward L. Lambert Fieldhouse and Gymnasium (`lambert_fieldhouse`) — Second-Pass Revision `revision_r01`

- **Building:** Rank 93 — Ward L. Lambert Fieldhouse and Gymnasium (`LAMB`, 800 W. Stadium Avenue, West Lafayette, IN 47907; 1937, Walter Scholer PWA Art Deco / Moderne)
- **Stable ID:** `lambert_fieldhouse`
- **Asset Path:** `modular/buildings/lambert_fieldhouse.blend`
- **Asset SHA-256:** `adf67130bfecb53c43bc25f56597db938555d09c77e4a5b7d32828eb868f7c2a`
- **Manifest Contract:** `local_coordinates: true`, centered at `(0, 0, 0)`, `placement_origin_xy_m = [-190.035, 531.692]`, exact `-0.6144°` 20-vertex Purdue ArcGIS FID 261 footprint, Scene `Building_lambert_fieldhouse`, Export Collection `Asset_lambert_fieldhouse` (`0` stray objects, `0` `Preview_Rig` cameras/ground planes)
- **Strict Reopened Audit (`inspection.json`, matching `@verifier-2`'s exact Sutherland-Hodgman 2D-clipped SAT `<= 5 mm`, `>= 0.005 m²`):**
  - `96` objects (`6` portable procedural PBR meshes [`43,836` verts / `29,186` faces], `90` native invisible Cycles `AREA` lights)
  - `45` procedural PBR materials, `6` self-contained packed RGBA textures (`LAMB_Packed_Heritage_Photo`, `LAMB_Packed_Motion_P`, `LAMB_Packed_Plaque_Lobby`, `LAMB_Packed_Scoreboard`, `LAMB_Packed_Spectator_Sign`, `LAMB_Packed_Wrestling_Banner`)
  - `0` stray objects, `0` cameras, `0 / 90` bad visible/glossy/transmission lights, `0` external images/libraries
  - Exact local bounds: `min = [-51.4480, -48.6558, 0.0000]`, `max = [49.9406, 47.1876, 21.6083]` (`101.3886 × 95.8434 × 21.6083 m`, matching GIS `Extrution = 69 ft = 21.03 m`)
  - **`sat_diff_material_overlaps: 0`**, **`sat_same_material_overlaps: 0`**

---

## Key Architectural Highlights (1:1 Matched to 19 Verified Sources)

### 1. Authentic 1937 PWA Art Deco / Moderne Exterior (`ext_01..ext_08`)
- **Replaces erroneous first-pass hollow barrel vault** with the real **monumental E–W pitched standing-seam silver-gray metal gable Fieldhouse roof** (`Z = 15.05..21.00 m`) with **6 north-slope exhaust/ridge stacks**, flanked on North and South by flat perimeter membrane roof strips with **3 square South mechanical penthouses** (`ext_08_roof_ortho_matched.png` vs `indiana_current_ortho_lamb.jpg`).
- **East & West Art Deco Gable Ends (`ext_03`, `ext_06` vs `sv_15`, `sv_16`):** **7 symmetrical stepped glass-block window bays** (`2 - 3 - 4 - 5 - 4 - 3 - 2` tiers high, separated by silver horizontal transoms) framed by **8 full-height fluted Indiana limestone pilasters** crowned with 3-step Art Deco ziggurat finials; solid Purdue dark red-brown brick corner bastions with limestone belt courses and rusticated base plinths; projecting **Art Deco Indiana limestone Spectator Entrance Pavilions** (`4` fluted pilasters, `3` pairs = `6` sets of white 8-lite double spectator doors, hanging black wrought-iron Art Deco cage lanterns, flanking glass-block ticket windows, `SPECTATOR'S ENTRANCE` packed plaque, and West entrance landing w/ black pipe rails).
- **North Facade (`ext_04`, `ext_05` vs `sv_08..sv_10`):** **10 equal bays of giant punched rectangular glass-block windows** framed by **11 full-height fluted Art Deco limestone pilasters** between NW/NE brick corner bastions above a rusticated limestone plinth with recessed white service/exit doors.
- **South Gymnasium Headhouse & Central Entrance Pavilion (`ext_01`, `ext_02`, `ext_07` vs `sv_01..sv_05`, `wiki_02`):**
  - Central **800 W. Stadium Ave Art Deco Pavilion** with **4 tall fluted Indiana limestone pilasters & ziggurat finials (`Z = 15.85 m`)**, 3 recessed limestone bays (3 pairs of white double doors w/ dark bronze transoms + hanging lanterns on 1F, paired industrial sash windows on 2F/3F), flanked by solid brick corner return piers.
  - Flanking 3-story East & West Headhouse wings over carved limestone basement plinth: **3 continuous horizontal multi-pane steel industrial ribbon bands** on the South facade; **1F and 3F clerestory ribbons framing a solid brick 2F band pierced by 6 narrow vertical slot windows** on East and West side elevations; and **4 large parallel N–S rooftop skylight monitor penthouses** on the Headhouse flat roof (`ext_08`).
- **Calibrated Neutral-Daylight PBR:** Deep variegated 1937 Purdue red-brown kiln brick, weathered warm Indiana buff limestone ashlar, cool silver-gray gridded translucent glass block, and brushed standing-seam metal roof calibrated for `MULTIPLE_SCATTERING, bg=0.16, AgX exposure=0.0`.

### 2. Complete Walkable Multi-Level Interior (`int_01..int_09`, `plan_01..plan_03` — 100% Native Illumination)
- **North Fieldhouse 200m Indoor Track & Field Arena (`int_01`, `int_02`, `plan_01..03`):**
  - **10 monumental solid-web riveted steel plate-girder arches** (wide center bay `u = -5.7..+5.7` cleanly framing the central lobby doors and glowing Purdue Track & Field LED scoreboard) + longitudinal steel purlins + acoustic roof deck + suspended industrial high-bay LED fixtures (1:1 matched to `wiki_01_interior_1938.jpg`).
  - **200-meter 6-lane deep red-terracotta Rekortan indoor oval track** with crisp white lane markings & start/finish line; Purdue charcoal infield featuring packed **Motion-`P` medallion**, long-jump runway + sand pit, high-jump mat + standards, pole-vault runway + landing pit + standards; and elevated North & South concrete/oak spectator bleachers strictly outside the track perimeter.
- **South Headhouse Level 1 (`int_03`, `int_04`, `int_06`, `int_07`, `plan_01`):**
  - **Grand Art Deco Terrazzo Lobby & Hall of Heritage (`int_03`):** Cream terrazzo with inlaid Old-Gold floor borders, fluted limestone piers, dark-velvet-backed illuminated oak/glass Purdue championship trophy cases, bronze `WARD L. LAMBERT FIELDHOUSE & GYMNASIUM — 1937` commemorative plaque, archival heritage collage, reception desk, and Art Deco benches opening directly through glass double doors into the Track Arena.
  - **Blake Wrestling Training Center (`int_04`, former 1937 pool):** Deep charcoal padded wrestling floor with twin regulation gold competition circles, padded gold/black perimeter walls, crisp forward-reading `PURDUE WRESTLING / BLAKE WRESTLING TRAINING CENTER` wall banner, and 3 cardio rowing ergometers.
  - **SW Health & Kinesiology Academic Advising & Student Lounge (`plan_01`):** Carpeted study lounge with oak tables, contoured ergonomic chairs, whiteboard, and ceiling LED troffers.
  - **East HK Biomechanics Lab (`int_06`):** Gait-analysis Rekortan runway, commercial treadmill, steel lab cabinets, workstations w/ monitors & ergonomic swivel chairs, and framed whiteboard.
  - **East Tiled Locker Room & ADA Restrooms (`int_07`):** Ceramic subway-tile wainscot, rows of steel athletic lockers w/ oak benches, 3 hinged toilet stalls w/ porcelain toilets & chrome latches, and 3-basin oak/bronze Shaker vanity w/ recessed toe-kick, hollow-rimmed oval porcelain sinks, gooseneck chrome faucets & dark-bronze framed reflective chrome mirror.
- **South Headhouse Level 2 & Level 3 (`int_05`, `int_08`, `int_09`, `plan_02`, `plan_03`):**
  - **Double-Height 1937 Upper Main Gymnasium (`int_05`):** Gleaming maple strip hardwood floor with **2 full side-by-side regulation basketball courts**, Purdue Motion-`P` center emblems, gold keys, ceiling-hung glass backboards & rims, padded gold wall wainscot, exposed steel roof trusses, and blue daylight pouring through the **4 real skylight monitor wells** & 3F clerestory ribbons.
  - **2F & 3F Health & Kinesiology Classrooms & Pavilion Conference/Film Suites (`int_08`):** Finished cream plaster walls (zero raw exterior brick indoors anywhere in the Headhouse!), carpeted floors, oak tables, contoured ergonomic swivel chairs, framed whiteboards, and oak instructor podiums.
  - **East & West Code-Compliant Switchback Stairwells (`int_09`):** Terrazzo treads w/ bronze nosings, smooth sloped plaster soffits, 26 dense vertical steel balusters (`<= 0.10 m`), flush turn caps, continuous wall-mounted handrails, topmost-floor safety guardrails, and full-shaft native lighting.
