# R212 Gamma Phi Beta (`gamma_phi_beta`) — Second-Pass Research Dossier

## 1. Identity & Asset Contract (Must Preserve Verbatim)
- **Chapter / Building:** Gamma Phi Beta — Delta Iota Chapter House
- **Street Address:** 810 David Ross Rd, West Lafayette, IN 47906 ("The Acres")
- **Purdue ArcGIS:** `BuildingShapesZip4` Layer 0, `FID 759`, `BLDG_ABBR = SOGFB`, `BUILDING_1 = 6948`, `OWNER = GREEK`
- **OSM Cross-Check:** Way `301841329` (`40.433767, -86.925847`)
- **USGS Ground Elevation:** `203.78 m` NAVD88 (`usgs_epqs_ground_elev.json`)
- **Architect / Builder / Date:** Drogo G. Panich (architect), McCarthy Davis Company (contractor), built April–September 1979 (18,000 net sq ft for 80 residents)
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `"gamma_phi_beta"` (no `massing_` prefix; keep `0` `massing` datablocks)
  - `scene`: `"Building_gamma_phi_beta"`
  - `collection`: `"Asset_gamma_phi_beta"` (sole scene collection; remove R1's stray `Render_stage_gamma_phi_beta`, 3 cameras, and stage plane)
  - `root`: `"AssetRoot_gamma_phi_beta"` (Empty at local `(0, 0, 0)`, identity transform; all meshes & invisible AREA lights parented to it)
  - `local_coordinates`: `true` (origin centered on transformed FID 759 bounds: `placement_origin_xy_m = [-1030.3176174569167, 706.9364654213132]`)

## 2. Exact GIS Footprint & Local UV Frame
Using PurdueMap's exact transform (`LAT0 = 40.4274, LON0 = -86.9137`, centered at `origin = (-1030.317617, 706.936465)`):
- **Orthogonal Local Basis:**
  - `+U` (ENE, `24.4188°`): `U = (0.910548, 0.413402)`
  - `+V` (NNW, `114.4188°`, facing David Ross Rd): `V = (-0.413402, 0.910548)`
- **12-Vertex Exact Footprint (orthogonal to `< 7 mm`):**
  - **Main 3-Story Rectangular Bar:** `U ∈ [-10.093, +10.099]` (**`20.192 m`** wide) × `V ∈ [-16.133, +16.137]` (**`32.270 m`** long)
  - **NNW Projecting Stair Tower (`+V`, David Ross Rd):** `U ∈ [-2.966, +0.052]` (**`3.018 m`** wide) × `V ∈ [+16.135, +19.531]` (projects **`3.396 m`** out; continues ~`2.8 m` inward on roof deck)
  - **SSE Projecting Stair Tower (`-V`, Parking Lot):** `U ∈ [+0.312, +3.220]` (**`2.908 m`** wide) × `V ∈ [-19.347, -16.131]` (projects **`3.216 m`** out; continues ~`2.8 m` inward on roof deck)
- **Geodesic Footprint Area:** **`671.19 m²`** (`~7,225 sq ft` per floor → `~21,675 gross sq ft` / `~18,000 net sq ft` across 3 floors, matching Fall 1979 *The Crescent* exactly! Note: ArcGIS `Shape__Area = 1160.34` is Web Mercator EPSG:3857 area scaled by `1/cos²(40.43°) = 1.727`.)

## 3. Verified Architectural Character & Material Schedule
Synthesized from Fall 1979 *The Crescent* p. 3 (`crescent_fall_1979_p3-03.png`), `official_delta_iota_house_fall_1979.jpg`, 2026 Purdue Panhellenic full-color photo (`panhellenic_gpb_2026.png`), and Google/Esri/Bing z19–z20 aerials:
1. **Cantilevered Ribbed Aluminized-Steel Roof Fascia Crown (`Z = 10.65 .. 11.80 m`):** Deep `~1.05 m` overhanging cantilevered soffit + `1.15 m` tall bright aluminized-silver vertically ribbed steel fascia skirt with crisp standing-seam ribs and dark coping cap wrapping the entire `20.19 × 32.27 m` main bar and terminating cleanly against both stair towers.
2. **Twin Rising Staircase Towers (`Z = 0.00 .. 12.55 m`):** Rise `0.75 m` above the roof fascia crown and extend `2.8 m` inward over the roof deck (`bing_z19_aerial.png`, `google_z20_aerial.png`); dark chocolate-bronze brick/fluted pilasters framing recessed ribbed bronze-steel center panels + narrow vertical stairwell slit windows + silver standing-seam penthouse caps.
3. **Ground-Floor Masonry Base (`L1`, `Z = 0.00 .. 3.45 m`):** Dark espresso-brown textured masonry base with crisp projecting dark-bronze horizontal stringcourse/drip belt at `Z = 3.45 m`.
4. **Upper Stories (`L2`–`L3`, `Z = 3.45 .. 10.65 m`):** Deep chocolate-bronze/espresso acrylic-coated vertical-ribbed steel siding (`panhellenic_gpb_2026.png`), crisp cream/off-white vertical corner trim accents, and **continuous 2-story recessed vertical window slots** (6 evenly rhythmic bays per `32.27 m` long facade; 2 paired slots on the `10.05/10.41 m` wide end bay + 1 slot on the `6.88/7.13 m` narrow end bay) uniting L2 & L3 aluminum windows via dark bronze-charcoal recessed metal spandrel panels.
5. **Matching Ribbed-Fascia Entry Canopies (NNW Main + SSE Parking Entry):** Bright aluminized-silver ribbed fascia canopies tucked cleanly into the L-corner beside each projecting stair tower (supported on slender dark-bronze square steel columns, NOT pasted onto the stair tower front face as in R1!), sheltering concrete entry landings, **hand-carved solid walnut/oak double entry door** with brass hardware, spherical milk-glass globe sconces, brushed-bronze `GAMMA PHI BETA • 810` plaque, and 3D pinned brushed-gold `Γ Φ Β` Greek letters.
6. **Roof Deck & Site Grounding:** Light-silver aluminized standing-seam roof deck (`Z = 11.45 m`) behind the overhanging fascia coping, 3 grouped rooftop exhaust/HVAC housings on the WSW (`-U`) deck matching `bing_z19_aerial.png`, neat paved approach walkways/steps, and layered multi-cluster evergreen foundation shrubs with Gamma Phi Beta pink carnation & hydrangea plantings.
