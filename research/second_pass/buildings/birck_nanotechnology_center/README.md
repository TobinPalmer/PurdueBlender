# Birck Nanotechnology Center (BRK) — Second-Pass Architectural Research Dossier

## 1. Identity & Geospatial Contract
- **Official Building Name**: Michael and Kay Birck Nanotechnology Center (`BRK`)
- **Campus Address**: 1205 Mitch Daniels Blvd (formerly 1205 W. State Street), Discovery Park, Purdue University, West Lafayette, IN 47907
- **Purdue ArcGIS Feature**: `BuildingShapesZip4/FeatureServer/0`, `FID 604`, `GlobalID {C34DA8CD-E37B-40F3-8963-0E302517014B}`, `BLDG_ABBR = BRK`
- **Asset ID**: `birck_nanotechnology_center` (`kind = detailed`, `local_coordinates = true`)
- **Master Placement Origin**: `[-927.1537475585938, -525.4301910400391]` m (`manifest.json`: `[-927.154, -525.43]`)
- **GIS Footprint Bounds (Local XY)**:
  - `X`: `[-57.597, +57.142]` m (`114.74 m` E–W span)
  - `Y`: `[-50.166, +50.829]` m (`101.00 m` N–S span)
  - Plan Area: `~8,739 m²` (`~94,066 sq ft` footprint; `187,000 GSF` across levels)
  - Vertical Envelope: `Z = 0.00 m` grade to `~13.5–13.85 m` main roof/parapet/prow, with screened rooftop mechanical penthouses & laboratory exhaust stacks rising to `~16.20 m` (matching baseline & GIS `NUM_LEVELS = 3`, `Extrution = 42 ft ≈ 12.80 m` main shell).

## 2. Historical & Architectural Context
- **Executive Architect & Lab Designer**: **HDR Architecture, Inc.** (Omaha, NE — also designers of NIST's Advanced Measurement Laboratory); **General Contractor**: Pepper Construction.
- **Construction & Dedication**: Groundbreaking 2003; completed September 2005; dedicated October 8, 2005 (`$58M–$60M` facility; named for donors Michael and Kay Birck, with major cleanroom naming by Donald and Carol Scifres).
- **Site & Orientation**: Located on the **south side of Mitch Daniels Blvd (West State Street)** in Purdue Discovery Park, immediately west of Bindley Bioscience Center (connected via an elevated second-floor walkway on the east side).
  - **CRITICAL ORIENTATION VERIFICATION**: Both the official Purdue GIS polygon (`FID 604`) and official Purdue photographs (`birck_official_front_2026.jpeg`, `purdue_ece_birck_2023.jpg`) confirm that the **signature curved glazed atrium facade, central protruding oxidized copper/bronze tower prow, and twin flanking entry vestibules face NORTH (`+Y`) toward Mitch Daniels Blvd**. (The first-pass model erroneously placed the bronze facade and entrance on the south elevation.)

## 3. Verified Exterior Architecture
1. **North Grand Frontage (`+Y`, facing Mitch Daniels Blvd)**:
   - **Central Oxidized Copper / Warm Bronze Prow** (`x ∈ [-4.69, +4.35]`, projecting to `y = +50.83 m`): Full-height rectangular panelized rainscreen tower (`5 panels wide × 12 courses high`) in variegated oxidized bronze/copper metal panels with crisp recessed dark reveal joints. Displays the dark bronze sign plaque with raised silver-white lettering: `MICHAEL AND KAY BIRCK / NANOTECHNOLOGY CENTER` on its lower-left (east) face.
   - **Sweeping Curved 3-Story Glass Atrium Curtain Wall** (`x ∈ [-16.55, +16.18]`): Full-height clear transparent glass curtain wall with crisp silver-anodized aluminum mullions (`12–13` horizontal transom bands) curving smoothly behind the central copper prow, exposing the bright multi-story atrium, white structural columns, open stair, and glass-railed upper walkways to passersby.
   - **Twin Projecting Entry Vestibules** (`x ∈ [-11.27, -7.49]` West and `x ∈ [+7.12, +10.92]` East): Single-story glazed aluminum vestibules with double glass doors and flat cantilevered silver-white metal entrance canopies flanking the copper prow.
   - **Splayed NW & NE Wings** (`6.9°` splay angle per GIS): Pale warm-gray/silver insulated architectural metal panels paired with grounded Purdue Discovery Park red-brown brick & Indiana limestone lower/accent bays, protruding vertical structural pilasters every `6.09 m` (`20 ft`) structural bay (exact GIS notches), continuous pierced ribbon glazing across all 3 floors, and projecting horizontal metallic solar louvers/sunshades.
2. **West & East Elevations**:
   - Symmetrical projecting stairwell/egress towers (`y ∈ [9.1, 28.2]`, projecting to `x = -57.60` W and `x = +57.14` E) with full-height vertical glazing illuminating the interior switchback stairs.
   - Discovery Park red-brown brick + Indiana limestone stringcourses + pale warm-gray lab metal panel cladding + pierced ribbon windows with horizontal sunshades.
   - East facade incorporates the glazed F2 Bindley Bioscience Center skybridge connector portal (kept cleanly within the GIS footprint); West facade incorporates the recessed mechanical/cleanroom service notch (`y ∈ [-13.7, +0.5]`) with intake louver banks.
3. **South Elevation & Rooftop Mechanical Plant**:
   - Cleanroom/lab research block back elevation (`y ≈ -44.9 m`) with SE recessed alcove, SW concrete service/dock screen walls (exact GIS projections to `y = -50.17 m`), recessed overhead loading dock doors, intake louvers, and pierced SE/SW lab ribbon windows.
   - Flat charcoal EPDM membrane roof (`Z = 12.90 m`) with continuous aluminum-coped perimeter parapet (`Z = 13.50 m`), central glazed atrium skylight monitor (`Z = 14.15 m`), and screened silver-gray louvered rooftop mechanical penthouses (`Z = 14.90–15.40 m`) topped by high-plume stainless-steel laboratory fume exhaust stacks reaching `Z = 16.20 m`.

## 4. Verified Interior Program & Spatial Organization
- **Soaring 3-Story North Glass Atrium**: Central social & circulation heart flooded with daylight from the curved north curtain wall and overhead skylight monitor. Features reception desk, white structural columns, warm timber acoustic ceiling baffles, monumental architectural staircase with integrated wood stadium seating, and F2/F3 glass-railed skybridges & balconies.
- **Scifres Nanofabrication Laboratory (`25,000 sq ft` ISO Class 3–6 Cleanroom, F1 Core + Viewing Gallery)**:
  - Public **Cleanroom Viewing Corridor** with floor-to-ceiling observation glass putting "science on display" right off the main atrium.
  - **Main White-Light Cleanroom Bay**: Raised perforated floor tiles, HEPA fan-filter ceiling grid, stainless wet-process benches, laminar flow hoods, wafer metrology stations, gowning airlock, and shared bio-cleanroom pass-through glove box.
  - **Amber-Lit Photolithography Bay**: Iconic UV-filtered yellow/amber illumination protecting silicon wafer photoresists, equipped with mask aligners, lithography steppers, spin coaters, and wafer racks visible through the viewing gallery.
- **Tiered 160-Seat Seminar Auditorium (`BRK 1001`, F1 SE)**: Raked seating, acoustic wood wall slats, lecture stage, podium, and dual projection screens.
- **Interdisciplinary Research Labs (F1–F3)**: Optics/laser tables, wet-chemistry & nanomaterials synthesis labs with epoxy benches and ducted fume hoods, vibration-isolated characterization & microscopy rooms (F2), and computational nanotech labs (F3).
- **Third-Floor Mechanical Air-Filtration Gallery (F3 Core)**: Dedicated air-handling units (AHUs), HEPA supply plenums, chilled-water headers, and maintenance catwalks serving the cleanroom below (matching Purdue's documented 3rd-floor air-filtration level).
- **Offices, Conference Suites & Support Core (F1–F3)**: 45+ faculty/research office spaces, glass-walled conference rooms, collaboration lounges, Bindley F2 connector lounge, twin glazed egress stairwells, passenger/service elevators, and multi-stall ADA restrooms on every floor.

## 5. Primary Sources Consulted
- `audit/birck_nanotechnology_center/sources/purdue_gis_feature_604_raw.json` — Official Purdue ArcGIS `BuildingShapesZip4` Feature 604 (`BRK`) polygon & attributes.
- `audit/birck_nanotechnology_center/sources/birck_official_front_2026.jpeg` — Official Birck Nanotechnology Center north frontage photo (copper prow, signage, curved glass curtain wall, twin canopies).
- `audit/birck_nanotechnology_center/sources/purdue_ece_birck_2023.jpg` — Purdue ECE exterior photo showing curved north glazing, interior F2 walkway/columns, copper prow, twin entry vestibules, and flanking pale metal panel wings.
- `audit/birck_nanotechnology_center/sources/purdue_news_birck_2005.html` — Purdue News Service Oct. 8, 2005 dedication release (HDR Inc., 187,000 sq ft, 25,000 sq ft cleanroom, bio/nano glove-box boundary, 3rd-level air filtration, Bindley 2F walkway, 12 conference rooms, 45 faculty offices).
- Web verification via Purdue University, HDR Architecture, and Pepper Construction documentation (retrieved during second-pass build).
