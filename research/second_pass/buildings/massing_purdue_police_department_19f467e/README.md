# R159 — Purdue Police Department / Oliver Perkins Terry House (TERY)

- **Asset ID:** `massing_purdue_police_department_19f467e`
- **Official Building Name:** Oliver Perkins Terry House (`TERY`, Building `1215`)
- **Address:** 205 S. Martin Jischke Drive, West Lafayette, IN 47907
- **History:** Constructed in **1957** (Price & Price, Inc.) as the Gable Courts Dining Lounge Center Building; renamed **Oliver Perkins Terry House** in 1961; expanded in 1965 and 1977; renovated in **1994** to serve as headquarters for the **Purdue University Police Department (PUPD)** and **Office of Emergency Preparedness (OEP)**.
- **Gross Area:** ~20,352 GSF (GIS footprint ground area: `1,687.02 m²`, 13-vertex closed polygon).

## Verified Primary Sources (`audit/massing_purdue_police_department_19f467e/second_pass/sources/`)
1. **Official Purdue GIS (`FID 275`, `purdue_gis_fid_275.json`):**
   - Exact 13-vertex structural footprint in Campus World XY: `X ∈ [-740.9433, -709.0679] m` (`31.88 m` E–W), `Y ∈ [-597.0826, -536.6788] m` (`60.40 m` N–S).
   - `NUM_LEVELS: 2`, `B: -9.7 ft (-2.96 m)`, `F01: 0.0 ft`, `R: 11.4 ft (3.47 m)`.
   - Local wall-aligned coordinates: `u_w = -15.77`, `u_sw = -6.98`, `u_ne = +5.97`, `u_se = +6.03`, `u_e = +15.84`; `v_s = -30.13`, `v_se = -25.68`, `v_sw = -15.08`, `v_ne = +25.72`, `v_n = +30.20`.
2. **Official Purdue BEP (`purdue_tery_building_emergency_plan.html`):**
   - Confirms **1 story above grade with a small utility basement**, housing Purdue Police Department, Office of Emergency Preparedness (`Rm 176`), Building Deputy (`Rm 170`, North wall AED), Administrative Services (`Rm 149`), Special Services (`Rm 158`), and hardened windowless concrete-walled **Public Safety Dispatch Center (`Rm 173`)** and **Records Section**.
3. **Official Purdue Exterior Photo (`purdue_terry_house_photo.jpg`):**
   - Looking NW along the East facade toward Mann Hall: confirms Mid-Century Modernist (1957) low-slung horizontal silhouette with Purdue red-brick masonry piers/wings, continuous curtain-wall ribbon glazing with warm bronze-anodized mullions running through warm russet-tan porcelain spandrel panels, lower hopper/awning glass band with horizontal transom bar, stepped **terracotta-red metal roof fascia**, projecting **East entrance canopy** centered near `v = -2.8..+3.0 m` featuring clean two-tier terracotta-red fascia, 4 dark-bronze posts creating **3 bays of diagonal X-cross-bracing** atop a low red-brick planter knee wall with Indiana limestone coping (North half of canopy), recessed dark-bronze entrance doors beside a solid red-brick pier (South half of canopy), gleaming galvanized cylindrical rooftop HVAC trunk ductwork on steel cradles, and lush flowering lavender/rose perennial foundation beds.
4. **Esri World Imagery Aerial (`world_imagery_tery_area.jpg`):**
   - Confirms exact site and rooftop layout:
     - **East facade:** centered projecting canopy (`u = u_e..u_e+3.6`, `v = -2.8..+3.0`), diagonal SE approach walkway, N-S sidewalk along S. Martin Jischke Dr., and curved North planting bed.
     - **Roof HVAC network:** central rectangular AHU (`u = +6.4..+11.5`, `v = -0.6..+3.2`), twin parallel E-W galvanized ducts (`v = +4.5` & `-1.4`), 4 North branching ducts (`u = -13.0, -8.1, -4.6, +2.1`), 1 South-center duct (`u = +2.3`), twin parallel East N-S ducts (`u = +12.1, +14.1`), 2x3 cluster of 6 NE rooftop exhaust vents, and SW diagonal roof cricket ridge.
     - **West facade:** projecting West service/patrol entry canopy (`v = -5.5..+6.0`) and fenced standby generator enclosure immediately North (`v = +6.5..+15.5`).
     - **SW notch:** tan ribbed metal-roofed covered patrol sally-port canopy (`u = -15.5..-7.1`, `v = -26.8..-15.2`) with evergreens along SW corner.
     - **South facade:** concrete entry plaza facing the VOSS Solar System model, white/red entrance brow, brick-and-limestone Purdue monument sign, and Purdue Blue Light emergency phone column.

## Asset Contract (`modular/manifest.json`)
- **Blend path:** `modular/buildings/massing_purdue_police_department_19f467e.blend`
- **Scene:** `Building_massing_purdue_police_department_19f467e`
- **Collection:** `Asset_massing_purdue_police_department_19f467e`
- **Root Empty:** `AssetRoot_massing_purdue_police_department_19f467e` at `(0, 0, 0)` (Campus World Space, meters)
