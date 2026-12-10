# R224 Zundo Family Dentistry (`zundo_family_dentistry`, `massing_zundo_family_dentistry_f840e2b`) — Second-Pass `revision_r01` Changelog

**Address:** 1827 Northwestern Avenue, West Lafayette, IN 47906 (Tippecanoe County Parcel `79-07-18-102-015.000-026`, Class `499`)
**Canonical Asset:** `modular/buildings/zundo_family_dentistry.blend`
**Builder Script:** `modular/buildings/build_zundo_family_dentistry_second_pass.py`
**Verified Blend SHA-256:** `17eb9f1bf2d93be53d211ee63f855c564d93b74a59e51a796099f10ca09a8a7f`

## Contract Preservation
- Preserved exact scene `Building_zundo_family_dentistry`, sole collection `Asset_massing_zundo_family_dentistry_f840e2b`, identity root empty `AssetRoot_massing_zundo_family_dentistry_f840e2b` at `(0, 0, 0)`, centroid-local coordinate frame (`placement_origin_xy_m = [-702.407752, 2039.751270]`), and exact T-shaped OSM/LiDAR footprint (`299.29 m²` vs OSM way `887558318` `299.30 m²` & 2018 Indiana LiDAR `objectid 431121`).
- Strict `min_z = 0.0000 m` (fixed first-pass `-0.050 m` subterranean sink).
- `34` scene objects: `6` semantic watertight meshes (`36,548` verts / `30,049` faces / `2,364` closed shells) + `27` ray-invisible AREA lights + root empty; `0` cameras, `0` fonts, `0` curves, `0` external libraries.

## Primary-Source Grounded Exterior Upgrades (`D01`–`D05`, `S01`–`S07`)
- **Authentic T-Shaped 5:12 Cross-Gable Shingle Roof (`D01`):** Replaced the inaccurate first-pass flat parapet stucco box with the exact 5-plane `5:12` (`22.6°`) pitched cross-gable weathered charcoal-taupe architectural shingle roof (`Z_EAVE = 3.20 m`, `Z_RIDGE = 5.479 m`), twin exact `45°` valleys with dark flashing, ridge caps, `0.45 m` boxed overhanging white eaves, solid sloped white gable rake overhang soffits, white aluminum perimeter gutters & grounded downspouts, 3 horizontal-louvered gable attic vents, and twin West-slope rooftop dental-vacuum vent stacks matching `S02_esri_aerial_z20_closeup.png`.
- **Material & Facade Fidelity (`D02`, `D03`):** Warm Indiana buff-tan running-bond brick wainscot (`0.00..1.04 m`), dressed pale Indiana limestone water-table (`1.04..1.124 m`, outer-half only so interior walls remain seamless floor-to-ceiling drywall), cream-putty horizontal clapboard siding (`1.124..3.20 m`), crisp white corner pilasters, and 15 real punched divided-lite clinical/office windows (including frosted privacy glazing on East ADA Restroom `104`) with exterior white casings, dressed limestone lug sills, 4-sided interior drywall reveals, and white wood interior casings & stools (`0` raw exterior masonry indoors).
- **Entries, Brand Signage & Site (`D04`, `D05`):**
  - **Primary SE Covered Patient Entry Porch (`S02`):** Glazed commercial double doors + sidelights facing the SE parking lot, concrete landing & accessible ramp apron, paired white square columns on limestone plinths, shingled canopy roof, twin coach lanterns, and official framed `"Zundo Family Dentistry • 1827 NORTHWESTERN AVE • DR. ERIK ZUNDO • DR. SARAH SAUTTER"` crescent-smile brand sign composited from `S07_zundo_official_logo.png`.
  - **South Gable Covered Parking-Lot Entry Porch (`S02`/`S05`):** Glazed storefront door aligned directly with the Central Clinical Spine Corridor (`X = -0.20`), paired white columns, shingled canopy, accessible concrete apron, and flanking lanterns.
  - **East Northwestern Ave Double-Sided Brick-and-Limestone Monument Sign (`S07`)**, twin West commercial split-system HVAC condenser units on concrete pads, and wider sculpted C∞ multi-lobed evergreen boxwood foundation shrubs rooted in dark mulch beds.

## Complete Walkable 11-Zone Dental Clinic Interior (`D06`)
1. **East Patient Reception & Waiting Lounge (`101`):** Warm honey quarter-sawn oak plank floor, slate-navy Zundo logo feature wall with official `S07` crescent-smile sign, oak-and-walnut check-in/check-out desk with dual workstations & executive swivel chairs, plush beveled (`profile=0.5`) navy/sage/cream armchairs on woven area rug, Children's Pediatric Play & Reading Nook (round table + colorful stools), Refreshment Bar (hollowed 3D stainless sink, upper/lower cabinets, articulated commercial coffee brewer with thermal carafe & green brew LED), illuminated `EXIT` sign, and an unobstructed Reception-to-Clinical Cross-Hallway archway leading directly into the Central Clinical Spine Corridor.
2. **Central Clinical Spine Corridor:** Speckled clinical VCT/terrazzo floor, slate-tile baseboards, recessed ceiling troffers, room plaques, ajar 2-panel shaker oak doors with stainless kickplates & chrome levers, and illuminated South `EXIT` sign over the South parking-lot exit.
3. **4 Windowed West Dental Operatories (`Op 1`–`Op 4`, Rooms `106`–`109`):** Each equipped with a sculpted ergonomic teal-slate dental patient chair (baseplate, pedestal, beveled cushions, horseshoe headrest, armrests, legrest), over-the-patient handpiece delivery unit with 3 chrome handpieces & stainless instrument tray, post-mounted overhead glowing LED dental operating light, twin 5-star rolling dentist/assistant stools with spoked chrome footrings, 12-o'clock rear slate-blue/white clinical cabinetry with hollowed 3D stainless handwashing sink & gooseneck faucet (`Op1` oriented to North interior partition to keep its South window 100% open), and wall-mounted digital panoramic X-ray / dental anatomy displays.
4. **Central Open-Pass-Through Sterilization Bay (`102`):** Glossy 3×6 running-bond white subway-tile backsplash, quartz counter, hollowed 3D stainless ultrasonic sink, upper/lower clinical cabinets, slotted 4-cassette instrument rack, and twin West-facing stainless benchtop steam autoclaves with blue doors, chrome handles, and glowing green LED cycle readouts.
5. **Digital CBCT / Panoramic X-Ray Imaging Alcove (`103`):** 3D upright CBCT/panoramic dental scanner (floor baseplate, main column, patient chin rest & dual handgrips, overhead rotating C-arm gantry with tubehead & flat-panel sensor), control desk, and 50" illuminated digital panoramic radiograph screen.
6. **4-Wall Subway-Tiled ADA Patient Restroom (`104`):** Full 4-wall glossy white subway-tile wainscot with slate bullnose cap, frosted East privacy window, closed oak vanity with hollowed 3D porcelain sink & mirror, stainless paper-towel dispenser & waste bin, smooth 24-segment commercial porcelain toilet + torus seat + brushed-chrome Sloan flushometer + twin wall-anchored stainless ADA grab bars + TP dispenser.
7. **North Suite & Utility Rooms (`105`, `110`, `111`, `112`):**
   - **Private Consultation Room (`110`):** Oak plank floor, woven rug, round walnut table + 4 upholstered swivel chairs, stocked walnut bookcase, and framed Dental Anatomy & Preventive Care chart.
   - **Doctors' Private Executive Office (`111`):** Walnut executive pedestal desk with monitor, keyboard, mouse & glowing brass lamp, leather swivel chair, twin sage/navy guest armchairs, and stocked walnut bookcase.
   - **Staff Breakroom & Kitchenette (`112`):** Oak kitchenette with hollowed 3D stainless sink, microwave, articulated French-door stainless refrigerator with water/ice dispenser & tubular chrome pulls, and bistro dining table with chairs.
   - **Dental Air Compressor & Vacuum Utility Room (`105`):** Articulated medical oil-free blue air compressor with twin pump heads, gauge & copper riser, articulated stainless dental vacuum suction unit with isolation feet, twin motor canisters, control panel w/ green `RUN` LED & overhead suction header, and commercial water heater with flue & copper supply lines.

## Fresh-Open Forensic Verification (`audit_zundo_r01.json` / `fresh_open_check.json`)
- **100% LITERAL ZEROES across every verifier-parity gate:**
  - `non_manifold_edges = 0` (`2,364 / 2,364` closed watertight islands)
  - `sat_4mm = 0 / 0 / 0` · `sat_6mm = 0 / 0 / 0` (true AABB-sweep exact 2D-clipped SAT, `dot >= 0.994`, `>= 0.1 cm²`)
  - `floating_gt_18mm = 0` · `floating_gt_25mm = 0` (exact surface-to-surface BVH BFS from `Z <= 0.12 m`)
  - `inverted_closed_shells = 0` · `mirrored_img_uvs = 0` · `smooth_gt65_edges = 0`
  - `blocked_glazing_structural = 0` · `window_blocked_by_furniture = 0` · `sky_leaks = 0`
  - `packed_images = 11 / 11` (`//textures/tex_zundo_*.png`, `bad_host_paths = 0` in both `img.filepath` & `packed_files`)
  - `materials = 56` (`flat_2node = 0`, `obj_coord_tex_brick = 0`, `wave_wood = 0`)
  - `lights = 27` (`visible_lights = 0`) · `stale_renders = 0 / 22`
