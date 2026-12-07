# Architectural Synthesis — Arthur G. Hansen Life Sciences Research Building (HANS, Rank 65)

- **Building ID:** `hansen_life_sciences` (`HANS`, Purdue GIS FID `237`)
- **Official Name:** Arthur G. Hansen Life Sciences Research Building (`201 S. University Street, West Lafayette, IN 47907`)
- **Architect / Era:** Scholer Corporation (Walter Scholer & Associates), completed 1983–1984, renamed Hansen in 1989.
- **Manifest Placement & Coordinate Frame:**
  - `scene`: `Building_hansen_life_sciences`
  - `collection`: `Asset_hansen_life_sciences`
  - `root`: `AssetRoot_hansen_life_sciences` at `(0, 0, 0)`
  - `placement_origin_xy_m`: `[-288.0, -570.0]`
  - Dominant building axis rotation: **`-1.2814°`** (clockwise from East/North), centered near local `(9.0, 2.0)`.
  - Exact 26-vertex GIS FID 237 local footprint bounds: `X ∈ [-22.802, 36.977]` (`59.78 m`), `Y ∈ [-20.821, 25.227]` (`46.05 m`), area `2,129.13 m²`.

## 1. Evidence Reconciliation (Photos + 2023 6-in Orthophoto + 2018 3DEP LiDAR + GIS FID 237)

Overlaying the exact 26-vertex GIS FID 237 polygon onto the 2023 6-inch Indiana orthophoto (`ortho_gis_overlay.png`) and extracting a 1 m spatial height grid from the 27,878-point 2018 Indiana 3DEP LiDAR LAS tile (`lidar_heightmap.png`) resolves every major massing, elevation, and facade discrepancy from the first-pass model:

1. **Photo Orientation Registered to East (University Street) Facade:**
   - Both `purdue_earchives_hansen_hall_2000s.jpg` and `purdue_hansen_event_photo_2022.jpg` show the **East facade** looking west from the University Street lawn (confirmed by the Purdue monument sign reading *Hansen Life Sciences Research Building / Center for Cancer Research*, midday sun casting shadows from the south/left tower northward onto the center brick bay, and exact pixel-ratio match to the GIS East facade: `7.43 m` SE brick wing : `5.50 m` SE tower : `14.10 m` center brick bay : `5.49 m` NE tower : `7.57 m` NE brick wing).
2. **Exact Vertical Datums Verified Against 2018 3DEP LiDAR (ground median `620.45 ftUS` = `0.00 m`):**
   - **Basement floor (`B = -13 ft`):** `Z = -3.962 m` (slab bottom `-4.262 m`, matching baseline `HANS_StructuralSlab_Basement`).
   - **4 Above-Grade Stories (`15 ft = 4.572 m` floor-to-floor):**
     - `F1` (Ground / Entry / Core Support): `Z = 0.000 m`
     - `F2` (Research Labs & Offices): `Z = 4.572 m`
     - `F3` (Cancer Research & Biochemistry Wet Labs): `Z = 9.144 m`
     - `F4` (Molecular Pharmacology / Imaging / Upper Labs): `Z = 13.716 m`
   - **Main TPO Flat Roof Deck (`Extrution = 60 ft`):** `Z = 18.288 m` inside a `0.46 m` parapet rising to **`Z = 18.75 m`** (LiDAR median across 2,888 main-roof points: **`18.75 m`**).
   - **Six Projecting Dark-Bronze Mechanical/Stair Towers (`R = 67 ft` + parapet):** Every one of the 6 perimeter towers (`~5.5 × 5.6 m` in plan: East NE, East SE, North Central, South Central, West NW, West SW) rises to **`Z = 21.05 m`** parapet top with a sunken inner roof well at `18.75 m` (LiDAR parapet rim `20.96–21.08 m`, inner well `18.72 m`).
   - **SW Rooftop Elevator / Mechanical Penthouse:** `u ∈ [-13.20, -6.68]`, `v ∈ [-20.00, -8.89]` (local `X ∈ [-4.64, 2.12]`, `Y ∈ [-17.97, -6.74]`), rising to **`Z = 22.43 m`** (LiDAR median across 358 points: **`22.43 m`**).
   - **1-Story East Entrance Vestibules & Fascia Canopy:** Flanking wings at `u ∈ [22.20, 27.65]`, `v ∈ [-7.15, -3.00]` and `v ∈ [3.05, 6.95]` rise to **`Z = 4.00 m`** (LiDAR median `3.90–4.03 m`), linked by a dark-bronze fascia canopy across the recessed central East entry court (`v ∈ [-3.00, 3.05]`).
   - **1-Story West Central Mechanical/Service Wing:** Between the NW and SW west towers (`u ∈ [-28.05, -22.42]`, `v ∈ [-6.20, 7.35]`), flat roof at **`Z = 5.05 m`** (LiDAR median `5.05 m`).
   - **1-Story SW Loading Dock / Receiving Bay:** Exact GIS polygon extension `u ∈ [-31.40, -22.83]`, `v ∈ [-18.93, -11.85]`, flat roof at **`Z = 5.25 m`** (LiDAR median `5.25 m`), with west-facing sectional overhead doors, concrete dock apron, rubber bumpers, and metal canopy.

## 2. Defining Late-Modernist Architectural Language (Scholer Corp., 1983–1984)

- **Main Masonry Envelope:** Warm terracotta/pinkish-red Purdue running-bond brick (`ULu/HANS` calibrated warm mid-red-brick with subtle tonal variation and natural buff-grey mortar) — **NO white horizontal limestone beltcourses** (those were invented in the first-pass model and contradict all real photos).
- **Signature Stepped-Drop ("Inverted-L") Horizontal Slot Windows:** On floors `F2`, `F3`, and `F4`, narrow deeply recessed dark-bronze-framed clerestory ribbon slots run along lab-bench walls and step down one full vision-pane module at the desk/corridor ends (clearly visible on both the center bay and outer corner wings in `purdue_earchives_hansen_hall_2000s.jpg` and `purdue_hansen_event_photo_2022.jpg`).
- **Six Dark-Bronze Horizontal-Paneled Towers:** Clad in dark anodized bronze-brown ribbed architectural metal panels (`~1.1 m` horizontal panel courses with subtle horizontal reveals and crisp mitered corner trim), dark anodized metal coping at `21.05 m`, pairs of lower intake louvers near grade, and vertical stacks of 3 narrow recessed stairwell/service windows on inward-facing side walls (visible on the NE tower south wall in `purdue_earchives_hansen_hall_2000s.jpg`).
- **Recessed Ground-Level Arcade & Entrance Court:** Below the overhanging `F2–F4` brick shell (`Z = 3.85 m` dark bronze soffit), the ground floor sets back behind perimeter masonry/bronze piers with dark-framed curtain glazing, twin recessed glass double-door entrance vestibules facing East, secondary North and South glass entries beside the central towers, and a West service/loading entry.
- **Rooftop Fume-Hood Exhaust & HVAC Arrays:** Light-grey TPO flat roof membrane populated with 7 coordinated lab exhaust-stack manifolds, cylindrical high-plume laboratory fume-hood exhaust stacks (`Z = 21.5–23.3 m`, visible above the East parapet in the 2022 photo), steel dunnage racks, insulated white supply/return ductwork (including the distinctive L-shaped NW white duct run and twin west fan units visible in `ortho_gis_overlay.png`), and the dark-bronze SW penthouse.

## 3. Multi-Level Walkable Interior Program (Basement + Floors 1–4)

Modeled from Purdue Institute for Cancer Research, Biochemistry, MCMP, and HANS Building Emergency Plan room functions (no restricted Purdue CAD available; faithful institutional lab architecture):
- **Basement (`Z = -3.962 m`):** Severe-weather shelter central corridor spine (B032/B038/B048/B054), **NMR Core Facility** (shielded superconducting NMR magnet bay + operator console), **Bioscience Imaging & XRAD Irradiation Suite**, **Animal Vivarium / Transgenic Core Support** (clean/dirty wash corridor, cage rack rooms), central mechanical/chiller/electrical rooms, elevator core & 4 perimeter stairwells.
- **Floor 1 (`Z = 0.000 m`):** Double-entry **East Main Lobby & Reception Atrium** (terrazzo floor, wood-slat accent wall, Purdue Institute for Cancer Research donor/directory wall, lounge seating, elevator lobby), **Cancer Research Administration & Development Offices** (Rm 100A–141), **Hansen Seminar / Conference Room** (large conference table, credenza, projection screen, acoustic ceiling), **Autoclave & Cold-Room Core** (Rm 116–132), **West Receiving & Loading Dock Bay**, restrooms, and 4 stairwells.
- **Floor 2 (`Z = 4.572 m`):** **Cancer Biology & Molecular Pharmacology Wet Labs** (island lab benches with black epoxy resin tops, overhead reagent shelves, lab sinks, ducted chemical fume hoods with glass sashes, biosafety cabinets, analytical balances, microscopes, $-80^\circ\text{C}$ upright freezers), **PI Faculty Offices** along the perimeter window drops, **Graduate Student Write-Up Alcoves**, **Tissue Culture Suite**, conference alcove, restrooms, elevator core, and stairwells.
- **Floor 3 (`Z = 9.144 m`):** **Biochemistry & Structural Biology Wet Labs** (dual-corridor modular research lab suites with fume hoods, HPLC/centrifuge instrumentation benches, glassware drying racks, chemical storage cabinets, eye-wash/safety showers), **Faculty Offices**, **Break Room / Research Lounge**, restrooms, elevator & stairwells.
- **Floor 4 (`Z = 13.716 m`):** **Drug Discovery & Translational Oncology Labs**, **Core Microscopy / Confocal Imaging Suite**, **4F Collaborative Research Seminar / Library Lounge**, **PI Offices**, mechanical chase access to the 6 perimeter air-shaft towers, elevator & stairwells.
- **100% Native Architectural Lighting:** Every room illuminated solely by Cycles invisible-to-camera/glossy/transmission calibrated ceiling area lights paired with physical recessed 2×4 LED lab troffers, lobby downlights, and under-cabinet task strips (`0` visible raw light boxes, `0` fake hidden fills).
