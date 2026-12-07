# Pi Kappa Phi (Omega Chapter) — Second-Pass Revision `r01` Changelog

- **Building Name:** Pi Kappa Phi (Omega Chapter)
- **Address:** 330 N. Grant Street, West Lafayette, IN 47906 (Purdue GIS FID 799)
- **Stable Asset ID:** `massing_pi_kappa_phi_50e4645`
- **Export Collection:** `Asset_massing_pi_kappa_phi_50e4645`
- **Scene Name:** `Building_massing_pi_kappa_phi_50e4645`
- **Asset Path:** `modular/buildings/massing_pi_kappa_phi_50e4645.blend`
- **Asset SHA-256:** `46c9cc81465a96a338bd0e54a8c633db8be6d7f731a57dc45d2e9315918bf793`
- **Builder Script:** `modular/buildings/build_massing_pi_kappa_phi_50e4645_second_pass.py`
- **Source Index:** `audit/massing_pi_kappa_phi_50e4645/second_pass/sources/source_index.json`
- **Baseline Backup:** `audit/massing_pi_kappa_phi_50e4645/second_pass/baseline/massing_pi_kappa_phi_50e4645_baseline.blend` (SHA-256 `5fb0a1ff41c5c5e6b811987051e03bd9c9750c39a128a35b2cb84569b4401694`)

## Automated Self-Audit (`self_audit_pkp.py`)
- **Objects in `Asset_massing_pi_kappa_phi_50e4645`:** `95` (`61` portable procedural PBR meshes [`36,395` polygons] + `34` invisible-to-camera/glossy calibrated native Cycles architectural area lights)
- **Leaked objects outside export collection:** `0`
- **External image / library dependencies:** `0` (100% portable procedural PBR materials)
- **Coordinate Frame / Bounds (identity campus world space per `modular/manifest.json`):**
  - World Bounds: `X = [300.003, 318.540] m`, `Y = [-89.487, -65.484] m`, `Z = [0.0000, 10.570] m`
  - Orthogonal UVZ Frame (`SW = (301.1946, -89.0919)`, `+0.553° CCW` matching all 9 GIS FID 799 footprint vertices): `U = [-1.070, 17.450] m`, `V = [-0.400, 23.503] m`, `Z = [0.0000, 10.570] m`
- **Different-Material Coplanar Overlaps (`<= 4 mm`):** `0`
- **Exterior Glass Panes / Blocked by Interior Walls:** `51` panes / `0` blocked

## Exterior Architecture Upgrades (Photo-Matched to V1, V2, V3, V4 & Esri Aerial A1)
1. **Symmetric 5-Part Tudor Stone Grant Street Facade (`V2`, `V1`, `V3`):**
   - Replaced flat baseline massing with warm random-coursed buff/tan/taupe Indiana limestone ashlar (`PKP_AshlarStone`) and cut Indiana limestone trim (`PKP_LimestoneTrim`).
   - Twin steep projecting front gables with smooth angled punched masonry walls (zero stair-step edges), overhanging dark-espresso rake bargeboards, attic 2-pane windows, paired 2F Tudor windows, and projecting 3-sided trapezoidal ground-floor bay windows capped by hipped dark chocolate-brown shingle roofs.
   - Flanking transition bays with narrow pointed-arch Gothic lancet leaded diamond-mullion windows on 1F and 2F windows tucked under dark-espresso eaves.
   - Central raised projecting stone entry block (`U = -0.52 m`) featuring **3 contiguous segmental Tudor stone arches** on smooth dressed pale Indiana limestone piers with continuous solid limestone spandrels & impost capitals, recessed porch with twin dark-wood benches, dark oak front entry door with brass kickplate, handle & gold `PKP` letters, flanking sidelights, continuous limestone belt ledge, twin 2F windows flanking the centered sculpted carved Indiana limestone **Pi Kappa Phi Heraldic Crest Shield & Scroll Panel**, upper frieze & coping parapet, and **3 iconic limestone-faced barrel-topped roof dormers** punched directly into the West roof slope.
2. **South & North Cross-Gables (`V4`, `A1`):**
   - Smooth angled punched South Cross-Gable with **twin tall vertical 3F attic windows** (exact match to `recruitment_wide_view_2023.jpg`), 2F double window, and 1F windows; matching North Cross-Gable (`A1`), with 100% planar diagonal valley miters and watertight rear hip-return crickets sealing cleanly against the East flat-roof parapet.
3. **Stepped East Residential Wing & Aerial-Verified Roof Deck (`A1`):**
   - Exact 9-vertex GIS FID 799 stepped East residential wing (`U = 10.755..16.300`, `V = 3.124..19.990`) with 3 stories of punched 2-pane Tudor windows, rear alley entry door w/ dark-bronze frame, upper vision glass lite, brass handle, exterior bronze sconce, limestone stoop & metal canopy, and continuous limestone parapet coping.
   - Mitered dark chocolate-brown shingle front/cross-gable roofs transitioning to the light-gray flat EPDM rear roof deck carrying 2 dark rectangular RTUs with fan grilles, 5 white vent stacks, and roof access hatch matching `esri_aerial_z19_330_n_grant.jpg`.

## Complete 3-Story Walkable Residential Interior (100% Native Lighting, Pier-Aligned)
- **Level 1 (`Z = 0.14..3.35 m` — Chapter Social, Formal, Dining & Commercial Kitchen):**
  - **Grand Entry Foyer & Open Oak Staircase:** Checkerboard cream/charcoal marble tile floor, sculpted open-ring forged-brass Tudor chandelier, walnut reception console w/ brass lamp, framed Pi Kappa Phi Composite Portrait Wall (3×8 portrait grid + gold banner), baseboards, and solid-oak staircase w/ contrasting walnut bullnose treads & handrail ascending to L2.
  - **South Formal Chapter / Great Room:** Honey-oak plank hardwood, deep Persian burgundy area rug, exposed walnut Tudor coffered ceiling beams, twin forged-brass chandeliers, carved Indiana limestone fireplace w/ raised hearth, glowing log fire, walnut overmantel, brass sconces & Pi Kappa Phi shield crest, twin sculpted rolled-arm dark-leather Chesterfield sofas + 3 leather club armchairs around walnut coffee table, upright chapter piano (ivory/ebony keys, sheet music, brass pedals) & bench, and built-in oak bay window seat.
  - **North Study / Library Lounge:** Honey-oak hardwood, deep Pi Kappa Phi royal-navy area rug, Tudor coffered beams & brass chandeliers, floor-to-ceiling walnut bookcases stocked with slim varied-width leather-bound library volumes, executive 8-seat oak study table w/ green-shaded brass banker's lamps, leather reading nook, and built-in oak bay window seat.
  - **Chapter Rec / Game Room:** Regulation 8-ft walnut & deep tournament-green felt billiards table w/ brass pockets, racked balls, cue sticks & 3-shade billiards pendant light, leather lounge sofa, wall-mounted TV, and walnut/granite snack bar w/ 3 bar stools.
  - **Rear Egress Hall, Powder Room & Enclosed Rear Egress Stair:** Direct corridor to Rear Alley Exit w/ glowing green `EXIT` sign, tiled Guest Powder Room, and two-story enclosed rear egress staircase (`L1 -> L2 -> L3`).
  - **Chapter Banquet Dining Room & Commercial House Kitchen:** Twin 6-seat oak banquet tables w/ brass chandeliers opening through a true punched **stainless-steel serving pass-through window** into a quarry-tiled Commercial House Kitchen with 6-burner gas range + cast-iron grates + dual oven doors + red knobs + stainless backsplash + exhaust hood, stainless walk-in cooler, center prep island w/ cutting board & stock pot, and East triple-basin stainless sink w/ gooseneck pre-rinse sprayer.
- **Level 2 (`Z = 3.60..6.42 m` — Brothers' Residential Floor):**
  - **West Front Study / Crest Alcove** projecting into the central stone block, **12 pier-aligned sunlit Brothers' Dormitory Suites** (solid-oak loft/bunk beds w/ ladders & navy blankets, inward-facing oak study desks w/ monitors & banker's lamps, wardrobes, crimson rugs), **2F Brothers' Study Lounge & Computer Study Room**, Grand Stairwell oak balustrade, and **2F Shared Tiled Gang Bathroom** (ceramic tile grid, 3-sink granite vanity w/ chrome-framed reflective mirror & arched faucets, 2 private toilet stalls, walk-in glass shower).
- **Level 3 (`Z = 6.68..9.18 m` — Tudor Attic Barrel-Dormer Suites, Gable Suites & East Wing):**
  - **3 Iconic West Barrel-Dormer Suites (`301`–`303`)** opening into curved barrel dormer window alcoves with built-in Grant Street study desks, **4 Gable Attic Suites (`304`–`307`)** tucked cleanly beneath the roof slopes, **4 Full-Height East Wing Dorm Suites (`308`–`311`)**, **3F Shared Tiled Gang Bathroom**, and fully furnished **3F Upper Lounge & Chapter Archive / Group Study Commons**.
