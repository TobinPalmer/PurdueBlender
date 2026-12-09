# R186 Sigma Alpha Epsilon (`massing_sigma_alpha_epsilon_fid849`) — `revision_r03` Changelog

- **Saved Asset:** `modular/buildings/massing_sigma_alpha_epsilon_fid849.blend`
- **Verified SHA-256:** `9401facfc6217de5da0173c6bf8fba98c60858c008011fd8a6086ceca1a29b0b`
- **Builder:** `modular/buildings/build_massing_sigma_alpha_epsilon_fid849_second_pass.py`

## Fixes Addressing Every `review_r02` Finding (F01–F06)

1. **F01 [Major · Ext+Int] — Unobstructed 2F & 3F North Communal Bathroom Windows:**
   - Reconfigured communal bathrooms to place 2 spacious toilet stalls on the NW side (`u=8.27..10.29`), an open sunlit daylight window bay (`u=10.35..11.94`) with a low oak dressing bench directly beneath the centered frosted North window (`u=10.55..11.78`), and 2 spacious subway-tiled shower bays on the NE side (`u=11.98..13.94`).
   - Verified `non_frame_blocked_glazing = 0` (down from 16) and confirmed visually in `r03_int_03_2f_bath_north.png` and `r03_ext_04_north_bath_win.png`.

2. **F02 [Major · Int] — Zero Floating Mirrors & Posters:**
   - Grounded all 11 bedroom dresser mirrors directly to dresser tops using twin vertical wood vanity stanchion posts (`it_dresser`).
   - Removed the slanted exterior south-wall decor face from `NWW` so `Int_Poster_D` never floats off the exterior wall.
   - Verified `floating_furn_islands_25mm = 0` (down from 12) and confirmed visually in `r03_int_04_2f_bed_mirror.png`.

3. **F03 [Major · Int] — Clean 2F Main Staircase Arrival & Corridor Door Casings:**
   - Clipped stair stringer/skirt tops flush below the upper floor slabs (`z_end - 0.010`) eliminating the triangular oak spike.
   - Mounted the Run 2 north wall handrail cleanly inside the stairwell against the north enclosure wall (`v=33.79`) with proper 90-degree oak wall returns at both ends and anchored bronze brackets (eliminating the protruding diagonal spear and dangling bracket).
   - Merged the twin 2F arrival/departure newels into a single unified architectural center-well oak newel post with molded collar & cap.
   - Closed the 2F/3F rear stairwell fire doors (`swing=2`) so full dual-side oak corridor casings read cleanly.
   - Confirmed visually in `r03_int_02_2f_stair_arrival.png`.

4. **F04 [Moderate · Ext] — West Portico Arch Pilasters, Single `406` & Clean Frieze:**
   - Grounded both springlines of the inner semicircular white limestone arch onto the entry landing with full molded limestone pilasters (plinth base, shaft, and impost capital).
   - Removed the duplicate `406` on the right entry pier (kept once on the left pier).
   - Added a slender lower architrave molding and seated `SIGMA ALPHA EPSILON` cleanly inside the flat limestone frieze band.
   - Confirmed visually in `r03_ext_02_west_portal.png`.

5. **F05 [Moderate · Ext] — Prominent Sunlit East `ΣΑΕ` & 0/0/0 Gutter SAT Gate:**
   - Relocated bold 3D beveled gold `ΣΑΕ` letters to the front balustrade of the center 2F East Juliet balcony backed by a slim dark-bronze mounting bar (`r03_ext_03_east_arcade_sae.png`, matching `sae_fall_lodge.jpg`).
   - Extended downspout wall straps 15 mm proud of pipe faces, eliminating all 12 `SAE_Gutter_Metal` 5 mm overlaps.
   - Verified strict `0/0/0` SAT coplanar overlaps at BOTH 4 mm and 6 mm across all 3 independent audits (`audit_report.json`, `sat_report.json`, `deep_audit.json`).

6. **F06 [Minor · Int] — 0 Flat Materials & Prop Polish:**
   - Added procedural micro-roughness and micro-bump enrichment pass in `main()` so all `110 / 110` materials are PBR/textured (`flat_mats = 0`).
   - Refined the 1F foyer brass urn botanical/floral arrangement (`r03_int_01_foyer_stair.png`).
   - Added a sleek dark-bronze A-frame tripod floor stand for acoustic guitars (`r03_int_05_nw_study_guitar.png`).
   - Increased mini-fridge placement margin/depth clearance so the 2F NW East mini-fridge sits well clear of the nightstand (`r03_int_06_nw_east_fridge.png`).
