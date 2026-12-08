# Second-Pass Architectural Research Dossier — Rank 153: Wayne T. and Mary T. Hockmeyer Hall of Structural Biology (`HOCK`)

- **Stable ID:** `massing_hockmeyer_hall_of_structural_biology_hock_4d524ab`
- **Address:** 240 S. Martin Jischke Drive, Discovery Park, West Lafayette, IN 47907
- **Architects / Planners:** AECOM + Moody Nolan (architects) with Research Facilities Design / RFD (laboratory planners); Storrow Kinsella (Discovery Park South Gateway courtyard landscape)
- **Dedicated:** October 2, 2009 (~65,690 gross sq ft; 3 occupied stories + enclosed rooftop mechanical penthouse + basement)
- **Primary GIS Footprint:** Purdue University BuildingShapes FeatureServer `FID 669` (58-vertex exterior ring; verified `0.9628` IoU with OSM Way `283274991`)
- **Primary Elevation Survey:** Indiana 2018 3DEP 5-ft LiDAR NDHM (`in2018_29951880_12_ndhm.tif`)

## 1. Exact Geodetic Alignment & Manifest Contract
- **Scene:** `Building_massing_hockmeyer_hall_of_structural_biology_hock_4d52` (Blender 63-char Scene ID limit preserving exact legacy manifest contract)
- **Collection:** `Asset_massing_hockmeyer_hall_of_structural_biology_hock_4d524ab`
- **Coordinates:** Identity campus world space centered at `CX = -635.9855, CY = -687.8624`, principal orthogonal axis rotated **`+7.40°` CCW** (`cos = 0.99167, sin = 0.12880`).
- **FID 669 World Bounds:** `X ∈ [-661.448, -610.523]` (`50.92 m`), `Y ∈ [-721.202, -654.522]` (`66.68 m`).

## 2. Surveyed 2018 3DEP LiDAR Heights (Correcting Legacy `11.40 m` Placeholder by `+9.0 m`!)
The legacy first-pass model used an unmeasured `11.40 m` flat scaffold and omitted the rooftop mechanical penthouse. Sampling `in2018_29951880_12_ndhm.tif` (`ndhm_heights_2018.json`) across HOCK's exact rotated `(u, v)` grid establishes every real-world roof datum:

| Building Zone | Local `(u, v)` Span (m) | Surveyed 2018 LiDAR Height | Modeled Datum |
|---|---|---|---|
| **NE 1-Story Brick NMR / Cryo-EM Wing** | `u = +6.59..+21.61`, `v = +14.73..+30.81` | `6.1 – 6.9 m` | Roof `6.10 m` / Parapet `6.85 m` |
| **North Recessed 2-Story Glazed Atrium** | `u = -4.5..+6.6`, `v = +8.6..+15.0` | `9.7 – 11.0 m` | Skylit Atrium Roof `10.80 m` / Coping `11.20 m` |
| **NW Cantilevered 2F Glass & Silver-ACM Prow** | Angled prow `u = -23.6..-4.5`, `v = +8.6..+23.5` | `14.4 – 15.7 m` | Portico Soffit `4.65 m` (on 3 round columns), Parapet `15.80 m` |
| **Curved 3-Story West Brick & Ribbon-Glass Wing** | Circular arc `u = -22.8..-10.7`, `v = -28.35..+8.46` | `14.8 – 16.0 m` | Roof `14.85 m` / Brick Parapet `15.80 m` |
| **3-Story Main East/South Lab Bar** | `u = -6.0..+21.61`, `v = -31.37..+15.5` | `14.8 – 16.0 m` | L1 `0.00`, L2 `4.95`, L3 `9.90`, Roof `14.85`, Parapet `15.80 m` |
| **Enclosed Silver-ACM Rooftop Mechanical Penthouse** | `u = -6.5..+19.5`, `v = -31.0..+14.0` | `19.6 – 20.6 m` (chiller fan wells `17.3–18.3 m`) | Screen Wall Parapet `20.40 m`, Recessed Fan Deck `17.40 m` |

## 3. Verified Architectural Exterior Features (1:1 to 13 Primary Sources)
1. **Sweeping Concave Curved West Facade (`sv_02`, `sv_03`, `sv_04`, `sv_08`):** Smooth circular-arc 3-story variegated Purdue red-brown running-bond brick wall (`Z = 0.00..15.80 m`) carved with a continuous 3-story curved curtain-wall ribbon alternating pale seafoam-blue-green spandrel glass and clear vision glass across L1–L3, framed by red-brick end piers + narrow full-height vertical slot window near the SW corner, crowned by the curved pale silver-white ACM rooftop mechanical penthouse (`Z = 15.80..20.40 m`) with 3 recessed dark-gray intake louvers.
2. **NW Cantilevered Silver-ACM & Glass Entry Prow (`sv_01`, `sv_02`, `sv_05`, `official_01`):** Dramatic 2-story pale silver-white ACM framed blue-green glass box (`Z = 4.65..15.80 m`) cantilevered over a recessed ground-floor glazed entry portico supported on **3 monumental brushed-silver cylindrical structural columns (`Z = 0.00..4.65 m`)**.
3. **North Discovery Park Entry Courtyard & 1-Story Brick NMR/Cryo-EM Wing (`official_01`, `sv_05`, `esri_z20_hock.jpg`):**
   - 1-story red-brown brick NE wing (`Z = 0.00..6.85 m`) with projecting brushed-silver vertical corner bay window, recessed blue-green ground-floor window wall, and brushed-aluminum dimensional signage on the brick parapet: **`WAYNE T. AND MARY T. HOCKMEYER / HALL OF STRUCTURAL BIOLOGY`**.
   - Circular stone-paved North Entry Plaza enclosed by the curved low red-brick seat-wall with cantilevered slatted-silver circular benches and lush plantings.
   - Recessed 2-story crystal-clear blue-green glass Atrium Curtain Wall (`Z = 0.00..11.20 m`) stepping up to pale silver-white ACM upper volumes (`Z = 11.20..20.40 m`).
4. **South & East Research Elevations (`sv_04`, `sv_07`, `sv_08`, `sv_09`):** SW recessed 3-story glazed stairwell/entry corner framed by a `20.40 m` tall silver-ACM portal tower; South-central `20.40 m` silver-ACM shaft w/ vertical slot window; SE 3-story solid red-brick lab mass; East red-brick facade with wide 2-story recessed L2/L3 blue-green glass & silver-ACM laboratory window bay + SE service enclosure; and rooftop enclosed mechanical penthouse containing 6 circular cooling-tower exhaust fan housings & aluminum duct manifolds (`esri_z20_hock.jpg`).

## 4. Interior Architectural Program (AECOM / Moody Nolan / RFD Structural Biology Facility)
- **Level 1 (`0.00..4.95 m`):** Grand 2-Story North Skylit Atrium & Discovery Lobby (terrazzo floor, vertical wood feature wall w/ backlit `WAYNE T. & MARY T. HOCKMEYER HALL OF STRUCTURAL BIOLOGY` plaque, monumental open steel-and-oak feature staircase rising to L2 Overlook, lounge sofas, botanical ficus plants); **NE High-Bay Cryo-EM & 800 MHz NMR Spectroscopy Suite** (tall `6.1 m` clear ceiling inside the NE brick wing housing iconic vertical cylindrical **800 MHz superconducting NMR magnet cryostat w/ silver access gantry**, **Titan Krios Cryo-Electron Microscope tower**, control consoles & operator stations!); **Curved West Collaborative Seminar / Lecture Room & Computational Structural Biology Suite** overlooking Martin Jischke Dr.; **South-Central Elevator Core + Men's & Women's Tiled ADA Restrooms** (floor-anchored stalls, ajar ADA stall w/ 3D porcelain toilet, 3-sink carved quartz vanities, mosaic square floor tile); **SE X-Ray Crystallography & Sample Prep Lab**; **SW Glazed 3-Story Switchback Stairwell**.
- **Level 2 (`4.95..9.90 m`):** L2 Atrium Overlook Gallery w/ framed glass balustrade; **NW Cantilevered Prow Conference Room** (floating glass-walled room overlooking Discovery Park); **Curved West Structural Biology Open Research Laboratories** (oak & black-epoxy island benches w/ 3D hollow recessed lab sinks, gooseneck faucets, tapered-neck/capped reagent bottles, fume hoods w/ glassware, analytical centrifuges, microscopes, `-80°C` bio-freezers & biosafety charts); **East Specialized Protein Crystallization & BSL-3 Containment Lab Suite** (behind viewing glass w/ airlock & biosafety cabinets); **East & South Faculty Offices** (oak desks, dual monitors, carved walnut bookcases w/ textbooks, framed Purdue structural biology art).
- **Level 3 (`9.90..14.85 m`):** **NW Cantilevered Prow Executive Structural Biology Seminar / Boardroom** (panoramic NW glass wall, sculpted walnut board table, cognac 5-star chairs, credenza, glowing molecular-structure presentation screen); **Curved West Biochemistry & Macromolecular Wet Research Labs**; **East Analytical Instrumentation & Faculty/Graduate Office Suites**; full SW & East 3-story switchback stairwells.

## 5. Collected Authoritative Sources (`audit/massing_hockmeyer_hall_of_structural_biology_hock_4d524ab/second_pass/sources/`)
- `footprint_fid669.json` — Exact 58-vertex Purdue GIS FID 669 ring in world XY & WGS84
- `ndhm_heights_2018.json` — Indiana 2018 3DEP 5-ft LiDAR NDHM (`in2018_29951880_12_ndhm.tif`) 2 m height grid
- `esri_z20_hock.jpg` & `esri_z20_hock_fid669_overlay.jpg` — High-res leaf-off aerial + calibrated `+7.40°` local `(u, v)` grid overlay
- `official_01_purdue_courtyard_hero.jpg` — Official Purdue News dedication exterior hero (North courtyard, brick wing signage, curved seat-wall, Atrium glass)
- `sv_01_nw_harrison_jischke.jpg` .. `sv_09_east_service_drive.jpg` (8 post-construction Street View shots incl. 2026-03 leaf-off West, SW, North, SE views) + `gsv_metadata.json`
