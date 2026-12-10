# Rank 94: Honors College and Residences South (`massing_honors_college_and_residences_south_c663781`, `HCRS`) — Ground-Truth Research Dossier

## 1. Identity, Manifest Contract & Authoritative Spatial Reference
- **Official Building Name:** John Martinson Honors College and Residences — South (`HCRS`, opened August 2016)
- **Street Address:** 1101 W. Third Street / corner of N. Russell St. & W. State St. (Mitch Daniels Blvd.), West Lafayette, IN 47906
- **Architects / Team:** CSO Architects (Indianapolis) + Hanbury Evans Wright Vlattas; structural engineer Fink, Roberts & Petrie; CM Messer Construction (**LEED Gold Certified**)
- **Manifest Metadata (`modular/manifest.json`):**
  - `id`: `massing_honors_college_and_residences_south_c663781`
  - `kind`: `massing` (**WORLD campus coordinates**, identity placement transform)
  - `file`: `modular/buildings/massing_honors_college_and_residences_south_c663781.blend`
  - `scene`: `Building_massing_honors_college_and_residences_south_c663781` (preserved exact baseline scene name)
  - `collection`: `Asset_massing_honors_college_and_residences_south_c663781`
  - `root_empty`: `AssetRoot_massing_honors_college_and_residences_south_c663781` at `(0.0, 0.0, 0.0)`
- **Authoritative 36-Vertex Purdue GIS FID 905 Footprint (`hcrs_footprint_36v.json`):**
  - World X: `[-502.124, -476.455]` (`25.67 m` total stepped span; two offset `~20.5 m` wide rectangular bodies stepped `~5.2 m` East-West at `Y = -162.36 m`, with `11.58 m` wide projecting end gable noses at North `Y = -134.05` and South `Y = -226.34`!)
  - World Y: `[-226.341, -134.048]` (`92.29 m` North-South)
  - WGS84 Centroid: `40.4257372° N, -86.9194775° W`
  - Nearest Manifest Neighbors (all `>= 19.6 m` away — zero risk of collision!):
    - South (`alpha_chi_rho_0cb591a`): `19.67 m` south across W. State St. (`Y = -246.01`)
    - North (`massing_honors_college_and_residences_north_3de3b7c`): `22.21 m` north across the Honors Pedestrian Plaza (`Y = -111.84`)
    - East (`massing_house_*` / `islamic_societyof_greater_lafayette_0130012`): `> 30.6 m` east across N. Russell St.

## 2. Major Legacy Defects Resolved via 2018 3DEP LiDAR & 2025/2026 Street View
1. **Missing 8-Meter Steep Pitched Charcoal-Slate Gable Roof & Dormers (CRITICAL):** The legacy `.blend` capped HCRS flat at `20.62 m` with a single tiny flat triangle. Our verified **2018 Indiana 5-ft 3DEP LiDAR NDHM** (`in2018_29951885_12_ndhm.tif`, `840` roof pixels: `p15 = 20.57 m`, `med = 22.97 m`, `p75 = 25.41 m`, `p95 = 28.03 m`, `max = 28.71 m`) + Esri z20 + upward-tilted Street View (`sv_02`, `sv_07`, `sv_08`, `sv_09`) confirm HCRS is crowned by a **continuous steep pitched charcoal-slate gable roof** (`eave ~17.85 m`, dormer ridge `~20.8 m`, end nose gable peak `~25.2 m`, main double-stepped gable ridge `~28.10 m`) lined with **11 East and 7 West dark-charcoal metal shed dormers**!
2. **True North Monumental Limestone Portal vs. Legacy Fictional South Entry:** Street View `sv_09_ne_portal_roof_up.jpg` confirms the main grand pedestrian entrance is on the **North facade (`Y = -134.05`)** facing the Honors Pedestrian Plaza — featuring a projecting 3-pier pale Indiana limestone colonnade portal flanked by stepped limestone seat-wall planters — while the SW corner (`sv_02`) houses a 1-story brick-and-white-precast-fascia enclosed service bay and the SE corner (`sv_07`) bears the official **`JOHN MARTINSON HONORS COLLEGE AND RESIDENCES`** brick-and-limestone monument sign!
3. **Soaring Projecting Stacked Teal-Glass Study-Lounge Towers:** Confirmed by `sv_02` (two 5-story stacked glass study towers on West courtyard elevation) and `sv_09` (one 4-story cantilevered stacked glass lounge tower on the East face of the North wing, `Y = -167.8..-162.3`), wrapped in crisp pale Indiana limestone horizontal spandrel bands!
4. **Rich Coherent Multi-Floor Living-Learning Interior (Replacing Bare Legacy Schematic Planes):** Per official John Martinson Honors College building tours & CSO Architects program (`honors.purdue.edu/admissions/walking-tour.php`, `csoinc.net`), Floor 1 houses the **40,000 sq ft Honors Academic Podium** (North Grand Entry Lobby & Honors Reception, **Honors Hall / Great Hall**, **Innovation Forum w/ glowing interactive programmable LED grid floor**, **STEAM Research & Maker Lab**, **Active Learning Seminar Studios**, **Computer Collaboratory**, **Reading Room & Fireside Community Living Room**, Faculty/Advisor Offices & 4-wall ADA Restrooms), while Floors 2–6 house **Pod-Style Residential Suites** (Double & Single student bedrooms, pod study lounges inside the projecting glass towers, floor community kitchens & restrooms) connected by North/South stairwells and central elevator lobbies!

## 3. Archived Primary Sources (`audit/massing_honors_college_and_residences_south_c663781/second_pass/sources/source_index.json`)
- **16 SHA-256-indexed primary files:** `hcrs_footprint_36v.json`, `esri_z19_context.jpg`, `esri_z20_hcrs.jpg`, `esri_z20_gis_overlay.jpg`, `hcrs_lidar_stats.json`, `hcrs_ndhm_heatmap.png`, `purdue_honors_2016_hero.jpg`, and **9 crisp 2025/2026 Google Street View captures** (`sv_01..sv_09`) documenting South, SW, SE, East, NE, and full 6-story pitched gable + dormer rooflines.
