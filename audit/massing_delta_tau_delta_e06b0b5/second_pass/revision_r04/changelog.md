# Revision r04 Changelog — Delta Tau Delta (`massing_delta_tau_delta_e06b0b5`)

**Date:** 2026-12-07
**Asset:** `modular/buildings/massing_delta_tau_delta_e06b0b5.blend`
**SHA-256:** `cc336b7142fd2a1fde9905b0623f9ec3497b4bb3ca5f30f392017327264d9b65`

## Visual QA Upgrades from `r03` -> `r04`
1. **Rich Authentic 1928 Tudor Brick & Slate Albedo (`delta_tau_delta_profile_image_2026-10-26.jpg` match):**
   - Narrowed brick mortar (`0.018` -> `0.013`), deepened muted warm mortar (`(0.17, 0.155, 0.135)`), and deepened Tudor clinker brick (`(0.125, 0.028, 0.016)` / `(0.058, 0.015, 0.010)`) to eliminate pinkish-salmon mid-distance washout under neutral daylight.
   - Deepened weathered English Tudor slate shingles (`(0.030, 0.036, 0.044)` / `(0.050, 0.056, 0.066)`, roughness `0.78`) matching Spring 2025 leaf-off aerials and historical photographs.
2. **Carved Limestone Delt Coat-of-Arms Plaque & Packed U.S./Delt Chapter Flags:**
   - Added packed procedural limestone bas-relief `DTD_Stone_Crest_Img` UV-mapped onto the carved stone plaque above the arched main portal.
   - Added packed procedural `DTD_Flag_US_Img` (13 stripes + star canton) and `DTD_Flag_Delt_Img` (Royal Purple / White / Gold tricolor w/ gold badge) double-sided UV flags flanking the 2F Entry Gable window.
3. **Zero Coplanar Interior Wall End-Cap Z-Fighting:**
   - Split all interior baseboards and wainscots in `add_int_wall()` into strictly separate front/back trim strips offset `2 mm` from plaster wall faces, completely eliminating the black end-cap Z-fighting strip at the Entry Foyer / Great Room archway.
4. **Chapter Room SE Corner Brick Closures (`int_f1_chapter_room`):**
   - Extended the East Stair Annex interior wall south from `Y = 95.92` to `Y = 95.55` on F1 & F2 and added full-height interior plaster + wainscoting closures along the Chapter Room SE corner (`X = 330.40..332.16, Y = 94.12..96.00`) so zero raw exterior red brick is visible indoors.
5. **3F Attic Roof Lining & Shed Dormer Clearance (`int_f3_attic_dorm`):**
   - Aligned the 1928 3F flat collar-tie ceiling (`X_M_W + 1.85 .. X_M_E - 1.85`) and sloped interior plaster attic lining strictly below the steep outer slate roof plane and shortened all 7 shed dormers (`depth = 0.92`) so zero dark slate roof edge or dormer cheek penetrates the 3F sleeping dormitory ceiling.
6. **Rec Room 75" Flat-Screen TV Window Clearance & Smooth Spherical Billiard Balls (`int_f1_rec_room`):**
   - Resized the Rec Room North wall flat-screen TV (`X = 315.96..317.64`) cleanly centered on the plaster pier with `20 cm` clearance from both adjacent North window casings.
   - Replaced cylindrical billiard balls with smooth UV spheres (`add_sphere`) for the cue ball and 15-ball rack.
7. **Bathroom Vanity Mirror Frame, Recessed Sinks & Gooseneck Faucets (`int_f2_bathroom`):**
   - Framed vanity mirrors in dark oak, added dark drain accents inside porcelain basins, tall chrome gooseneck faucets, and chrome soap dispensers.
