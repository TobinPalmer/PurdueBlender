# Revision `r01` Changelog — Philip E. Nelson Hall of Food Science (`NLSN`)
**Asset ID:** `massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b`  
**Asset Path:** `modular/buildings/massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b.blend`  
**SHA-256:** `e51a4784f2d80c05ab722f7e97e554b6610745625577a8043d1540e3bccb760e`

## Summary of Second-Pass Rebuild (`revision_r01`)
Rebuilt Philip E. Nelson Hall of Food Science (`NLSN`, 745 Agriculture Mall Drive, Purdue GIS FID 250) from scratch into a photo-verified, full-interior, 100% portable Blender asset (`13` meshes, `52` invisible Cycles `AREA` lights, `66,580` verts, `52,577` polys, `6/6` packed RGBA textures).

### 1. Exterior Architectural Fidelity (Verified vs. GIS FID 250, Esri z20 Aerial & 11 March-2026 GSV Views)
- **Exact Footprint & Identity World-Space Placement:** Preserves exact 24-vertex Purdue GIS FID 250 footprint rotated `-1.3405°` in campus world space (`X ∈ [-181.90, -121.72]`, `Y ∈ [-682.07, -611.27]`, `Z ∈ [0.00, 20.92] m`), identity transforms on `AssetRoot_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b` inside `Asset_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b`.
- **Corrected 3-Story + Stepped South Pilot Plant Massing:** Resolves first-pass model's misinterpretation of GIS `NUM_LEVELS=5` using explicit Purdue GIS floor elevations (`B=-16 ft, F01=0, F02=16 ft, F03=31.3 ft, R=46.6 ft = 14.20 m`), modeling the true 3 tall laboratory stories above grade stepping down to the 2-story High-Bay South Pilot Plant (`10.60 m`) and 1-story SW skirt wing & SE covered loading-dock porte-cochere (`5.25 m`).
- **All Three Pedimented Entrance Pavilions:**
  - **North Main Entrance Pavilion (`12.6 m` wide, peak `17.50 m`):** Two round red-brick columns on smooth limestone plinth bases, recessed 2-story loggia, silver-anodized 3-bay storefront vestibule doors, Floor-2 curtain wall, Floor-3 5-unit ribbon window, and pin-mounted silver **`PHILIP E. NELSON HALL OF FOOD SCIENCE`** lettering on the NW spandrel + NW brick-base Purdue monument sign.
  - **West & East Projecting Pavilions (`10.86 m` / `10.97 m` wide, peak `17.30 m`):** Two square brick piers each, recessed double doors & glazing, East concrete entrance steps with cheek walls & iron handrails.
- **Exact Masonry & Fenestration Rhythm:** Multi-tone red-brown Purdue brick, proud horizontal split-face Indiana limestone belt courses & coping, smooth pale limestone infill piers across the entire Floor-3 clerestory ribbon, exact window bay counts on all 4 facades (including South Pilot Plant's 11 high clerestory square windows + SE mechanical intake louver and SE 3-pier covered loading dock).
- **Esri z20 Verified Roofscape:** White TPO tapered roof membrane, large `42.8 × 10.6 m` copper-terracotta standing-seam hipped mechanical penthouse (`z = 18.75 m`), two symmetric central lab fume-hood exhaust penthouses with twin high-plume cylindrical stacks (`z = 20.92 m`), SE condenser AHU + rooftop ductwork, and Pilot Plant exhaust vents.

### 2. Complete Walkable 3-Story + High-Bay Interior
- **Double-Height North Main Atrium (`1100`):** Terrazzo flooring, slatted oak & quartz reception desk, bronze World Food Prize dedication plaque honoring Dr. Philip E. Nelson, wall-mounted building directory, contoured 3-seat lounge sofas with gold accent pillows & glass-top walnut coffee table, grand open oak staircase with continuous sloped oak handrails, and Floor-2 oak/glass overlook gallery.
- **High-Bay 2-Story Food Science Pilot Plant (`1120`):** Sealed gray epoxy floor with stainless trench drains, overhead safety-yellow bridge crane & hoist, color-coded overhead process/chilled utility piping, 4 jacketed stainless aseptic fermentation/processing vessels with elevated operator catwalk & yellow safety rails, HTST plate pasteurizer & manifold-mounted holding-tube skid, aseptic bottling conveyor, stainless prep tables, institutional header sign, and Floor-2 glazed observation corridor.
- **Skidmore Food Product Development Lab (`1145`), Room 1215 Tiered Lecture Hall & Room 1195 Seminar Room:** Commercial stainless culinary islands, range wall & canopy exhaust hood, convection ovens; 6-tier 48-seat lecture hall with `FS 443` projection screen & podium; 14-seat walnut seminar conference room.
- **Floor 2 & Floor 3 Research & Teaching Suites:** Sensory Evaluation Laboratory (`2125`) with 8 partitioned tasting booths, stainless pass-through hatches, panelist check-in counter, tasting table & prep kitchen; Food Microbiology (`2150`) & Food Chemistry (`2180`) Teaching Labs with black epoxy islands, analytical balances, glassware, and chemical fume hoods; Departmental Faculty Offices (`2200`); Floor-3 Graduate Commons (`3100`), Whistler Carbohydrate Labs (`3155`), Processing Lab (`3120`), Analytical HPLC Suite (`3190`), and Research Offices (`3220`).
- **ADA Restrooms (6 across Floors 1–3) & Grounded Enclosed Fire-Rated Stairwell + Dual Elevators:** Unobstructed South-wall vanities with flush rectangular recessed porcelain undermount sinks (`24 mm` collar overlap), articulated oak/walnut cabinets, glossy mirrors, and 3 enclosed toilet stalls; grounded multi-story stairwell with structural landing columns, dense balusters, and stainless handrails.

### 3. Reopened Independent-Grade Audit Results (`audit_report.json`)
- **Polygon/Quad-Level 2D-Clipped SAT (`<= 6.0 mm`, `>= 0.003 m²`):** **`0` diff / `0` same**
- **Exact BVH Raycast Blocked Exterior Glazing:** **`0 / 272` blocked**
- **Native Invisible Cycles Area Lights:** **`52` lights, `0 / 52` bad visible lights**
- **Portability:** **`6 / 6` packed RGBA textures, `0` unpacked external images, `0` linked libraries**
