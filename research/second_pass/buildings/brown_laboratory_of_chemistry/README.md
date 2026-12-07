# Brown Laboratory of Chemistry (`brown_laboratory_of_chemistry`, Rank 23) — Second-Pass Architectural & Interior Dossier

- **Official Name:** Herbert C. Brown Laboratory of Chemistry (`BRWN`)
- **Address:** 560 Oval Drive / 425 Central Drive, West Lafayette, IN 47907
- **Architect / Dates:** Scholer Corporation (Walter Scholer & Associates), 1970–1973; dedicated 1987 in honor of 1979 Chemistry Nobel Laureate Prof. Herbert C. Brown
- **GIS Identity & Local Frame:** Purdue GIS FID 247 (`BLDG Building Primary`), local origin `placement_origin_xy_m = [145.5986824, -90.6512413]`, main axis rotated `+0.49207°` CCW from campus East; envelope `112.24 m E–W × 35.80 m N–S`
- **Asset:** `modular/buildings/brown_laboratory_of_chemistry.blend` · **Scene:** `Building_brown_laboratory_of_chemistry` · **Collection:** `Asset_brown_laboratory_of_chemistry`

## Verified Exterior Architecture (Multi-Viewpoint GSV + Esri Aerial + Official Photos)

1. **Five-Story Main Laboratory Block (`u ∈ [-32.92, +48.80]`, `v ∈ [-16.45, +16.35]`):**
   - **Warm Red-Brown Running-Bond Brick** walls across 6 structural laboratory bays (`Bay 1..Bay 6`), topped by a continuous **1.55 m tall vertical-panelled pale precast concrete parapet fascia** with recessed vertical joint grooves (`~0.60 m` rhythm) and dark metal coping.
   - **10 Sculpted Pale Precast Concrete Exhaust/Structural Piers (5 North + 5 South):** Located at exact GIS centers `u = -17.87, -4.95, +8.06, +21.05, +34.01` (`~3.18 m` wide, projecting `~1.20 m` proud of brick). Each pier features a prominent central vertical protruding spine (`~0.35 m` wide) flanked by concave/chamfered transition cheeks, rising `~1.40 m` above the roof parapet with a stepped central crown peak.
   - **Full-Height Vertical Dark-Bronze Window & Spandrel Ribbons:** Every one of the 6 bays on BOTH North and South facades contains **4 continuous 5-story vertical dark-bronze anodized aluminum window strips** (24 North + 24 South = 48 main strips), plus recessed corner glazing slots tucked against the inner pier returns. Each floor module alternates tall clear/lightly-tinted vision glass (split by a crisp upper transom bar) with dark-bronze/charcoal opaque spandrel glass spanning floor slabs and duct plenums.
   - **Symmetric Brutalist Precast Concrete North & South Main Entrance Porticos (`1199Q/C` North & `1199B` South):** Four sculpted concave-fluted precast concrete portal piers framing 3 deep rectangular entry bays (recessed glazed bronze double doors & sidelights in center bay) with vertical white cylindrical wall sconces mounted on each pier, flanked on both East and West by matching 5-slot vertical precast concrete arcade screens.

2. **West Wetherill Bridge Connector (`u ∈ [-56.08, -37.06]`, `v ∈ [-8.28, +8.27]`):**
   - **Floors 2, 3, and 4 ONLY (`Z = 3.85 .. 15.40 m`):** Completely open pedestrian breezeway at Ground Level (Floor 1) supported on **4 square precast concrete pilotis columns** (`brwn-1-floorplan.jpg`, `gsv_nw_bridge.jpg`).
   - **Precast Concrete Vertical-Fin Curtain Wall:** Both North and South elevations are clad in pale precast concrete with a projecting vertical structural pier separating **8 west vertical dark-bronze glass/spandrel slots** (between deep concrete fins) from **3 east vertical slots**.
   - **West Stairwell Step-In Wing (`u ∈ [-37.06, -32.92]`):** Solid warm red-brown brick vertical shaft topped by the continuous vertical-jointed precast parapet fascia.

3. **East Stairwell / Lab Wing (`u ∈ [+48.80, +56.05]`, `v ∈ [-9.14, +9.19]`):**
   - Warm red-brown brick with **3 full-height vertical dark-bronze window strips** on the north half of the East face, **2 vertical window strips** on the North return (above a low brick-walled liquid-nitrogen/cryogen tank service enclosure), **East Ground Entrance Vestibule (`1199R`)** with precast concrete canopy hood, and solid brick Bay 6 East return.

4. **Rooftop Mechanical Penthouse & 8 Fume-Hood Exhaust Fan Houses (`esri_aerial_brwn_zoom.png`):**
   - **Central Raised Mechanical Penthouse** (`~24 m × 12 m`, pale precast concrete/metal panels, flat gravel roof with central ridge curb) over Bays 3–4.
   - **8 Symmetric Fume-Hood Exhaust Fan Houses** arranged in 4 North–South pairs (`u ≈ -29.5, -5.5, +20.5, +44.5`), each with sheet-metal fan housing and flanking arrays of vertical cylindrical stainless-steel exhaust stacks, linked by dark rooftop walkway pads.

## Verified 5-Floor Walkable Interior (`brwn-1`..`brwn-5-floorplan.jpg` + Official Lab Photos)

- **Elevation Basis:** Floor 1 seated cleanly at `Z = 0.00 m` (omitting below-grade subterranean basement/utility tunnels from the campus mesh so the asset rests flush on grade at `Z = 0.00 m` with zero floating base in `sp_render.py` and campus master). Floor-to-floor height `3.85 m` (`F01 = 0.00`, `F02 = 3.85`, `F03 = 7.70`, `F04 = 11.55`, `F05 = 15.40`, `Main Roof = 19.25 m`, `Parapet = 20.80 m`, `Pier Crowns = 22.15 m`, `Penthouse Top = 23.60 m` — matching GIS `R - F01 = 63.75 ft = 19.43 m` within 18 cm!).
- **Vertical Circulation Core (All 5 Floors):** Full-length double-loaded E–W terrazzo/tile central spine corridor (`1199A`–`5199A`), 3 open-shaft walkable multi-flight stairwells (`H` West, `J` Center, `K` East) with landings, sloped handrails, balusters, and framed fire doors, 2 passenger elevators (`E`, `F`) + 1 freight elevator (`G`) with stainless steel doors & call panels, and finished Men's & Women's restrooms (`43`/`45`) on every floor.
- **Floor-Specific Program Traced from Official Purdue Chemistry Plans:**
  - **Floor 1:** North & South Entrance Lobbies (`1199B`/`1199C`/`1199Q`) with Herbert C. Brown Nobel Laureate display showcase & 3D borane molecular sculpture, General Chemistry Suite (`1142/1144`), Journal Office (`1152`), Dai Drug Discovery Lab (`1153–1159`), Staff Lounge (`1165C`), East & West vestibules, and 8 full chemistry labs with chemical island benches & banks of vented fume hoods.
  - **Floor 2:** Wetherill Bridge **Department of Chemistry Main Office (`2100/2104`)**, **Procurement (`2107`)**, and **Copy Center (`2105`)**; **Central Prep Lab (`2145/2151/2155`)**; **Organic Prep Lab (`2182/2184`)**; plus 10 chemistry laboratories.
  - **Floor 3:** **Central Instrument Facility (`3154`)** featuring **Bruker Ascend 500 superconducting NMR cryostats** (grounded in `purdue_chem_facilities4.jpg`), safety stanchions/chains, cryogen dewars, and spectrometer workstations; **Simpson Laser Lab (`3184`)** with optical laser table; **Analytical Teaching Labs (`3165/3171/3175`)**; Wetherill Bridge **Biology / Grutzner Labs**; and synthetic research labs.
  - **Floor 4:** Wetherill Bridge **Large Conference / Seminar Room (`4100`)** & **Organic Faculty Offices (`4103 A–E`)**; **Instrument Facility (`4155`)**; **Science IT (`4182/4184`)**; and synthetic/analytical research labs.
  - **Floor 5:** **Inorganic Conference Room (`5130`)**, **West Instrument Room (`5120`)**, **Emeritus Offices (`5184/5186`)**, **TA Office (`5185`)**, and chemistry research labs.
