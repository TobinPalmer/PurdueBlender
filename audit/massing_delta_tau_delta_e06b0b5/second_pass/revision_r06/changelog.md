# Revision r06 Changelog — Delta Tau Delta (`massing_delta_tau_delta_e06b0b5`)

**Date:** 2026-12-07
**Asset:** `modular/buildings/massing_delta_tau_delta_e06b0b5.blend`
**SHA-256:** `95890d50813fd37e30f3da25dfaa121fad1f73dbe99c8112db4e4ca54bb1bb95`

## Exterior Upgrades (`r05` -> `r06`)
1. **1970 North Addition Shed Dormers (`V3` Snowy photo & `A1/A2` Spring 2025 z=20):** Replaced all 10 triangular pitched dormers with authentic low **shed dormers** matching the real post-1970 wing visible in `delta_tau_delta_profile_image_2026-10-26.jpg` and `wayback_202503_z20_xygrid.png`.
2. **1928 Central Entry Gable Diamond Diaper Brickwork (`V1` 1961 Cover):** Implemented true procedural 45° diagonal dark-clinker diamond diaper brickwork (`DTD_Brick_Diaper`) across the Entry Gable peak.
3. **1928 Great Room Round-Arched Windows (`V1` & `V3`):** Refined the 3 semicircular 1F arches to continuous moulded red-brick arch rings with crisp Indiana limestone springers and crown keystones (removing chunky floating alternating white blocks).
4. **1928 Central Entrance Arch Portal (`V1` & `V3`):** Upgraded to a deeply recessed dark-oak Tudor double door with leaded vision lights, radial bronze arched fanlight transom grille, wrought-iron strap hinges, brass hardware, and detailed iron/glass wall lanterns.
5. **1928 Recessed Corbelled Connector (`V1`):** Added true blind-arcaded brick arch crowns between the 5 corbel piers below the limestone coping and tightened the 1F leaded casement proportions.
6. **Material & Gable Verge Calibration:** Tightened brick mortar width (`0.0085`) and deepened mortar/brick albedo for rich authentic Tudor brick under neutral daylight sky; aligned limestone gable verge coping flush with the gable plane so zero slivers protrude through slate slopes.

## Interior Upgrades (`r05` -> `r06`)
1. **Modeled Physical Ceiling Fixtures in Every Room:** Added brass/frosted-glass semi-flush ceiling drum fixtures in all 1F Library, 1F Rec Room, 2F/3F residential suites, 2F Corner Suite, 2F Study Lounge, and 3F Cold-Air Sleeping Dormitory; 3 recessed LED troffers in the 1F Commercial Kitchen; and recessed LED downlights in all group bathrooms.
2. **2F President's Suite & Grand Stairwell Separation:** Added private interior partition wall + door separating the 2F Entry Gable President's Suite from the open 2F Grand Stairwell, plus clean dark-oak ceiling fascia & plaster soffit skirt around the 1F-to-2F stairwell cutout.
3. **Refined Procedural Wood Grain & Kitchen/Bathroom Realism:** Upgraded `_make_wood_mat` to eliminate regular corduroy striping on wainscoting, tables, and benches; calibrated kitchen stainless steel (`Metallic=0.90`, brushed albedo, backsplash panel, balanced `160W` lights); added glazed subway-tile wainscoting & translucent daylight-transmitting frosted privacy glass in bathrooms.
4. **Richer Furnishings & Chapter Identity:** Added welcome runner rug & framed chapter composite in 1F Foyer, fireplace andirons & twin brass mantel sconces + framed portraits + coffee table books in 1F Great Room, framed wall art in 2F Corner Suite, and aisle runner, oak footlockers, baseboards & framed Delt pennant in 3F Attic Dormitory.

## Geometric Verification
- `diff_mat_coplanar_overlaps`: **0** (verified across all 41 mesh groups / 90 objects).
- Manifest bounds strictly preserved: `X=[312.42, 336.20]`, `Y=[61.06, 104.26]`, `Z=[0.0, 17.39]`.
- 100% portable procedural PBR + 5 packed procedural images, 0 external links, 0 leaked objects, 0 cameras.
