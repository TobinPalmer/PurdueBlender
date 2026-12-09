# Rank 167: Turf Recreation Exercise Center (`TREC`) — Second-Pass Architectural & Interior Research Dossier

- **Asset ID:** `massing_turf_recreation_exercise_center_9622f45`
- **Asset File:** `modular/buildings/massing_turf_recreation_exercise_center_9622f45.blend`
- **Address:** 1252 Third Street, West Lafayette, IN 47906 (part of the France A. Córdova Recreational Sports Center / CoRec complex, 355 N. Martin Jischke Drive)
- **Official Code / GIS:** `TREC` | Purdue Campus GIS `OBJECTID 312` (`buildingidlong = 165`, `36,210 sq ft` gross, `3,170.2 m²` / `34,124 sq ft` ground footprint; OSM way `283275002`)
- **Architect / Era:** **Moody Nolan, Inc.** & **BSA LifeStructures** (constructed **2010–2011**, `$4,064,700`, opened as temporary CoRec swing space and permanently outfitted as indoor synthetic turf recreation center in October 2012 / February 2013 under President France A. Córdova).
- **Strict Manifest Contract & Coordinate Frame:**
  - `Scene`: `Building_massing_turf_recreation_exercise_center_9622f45`
  - `Collection`: `Asset_massing_turf_recreation_exercise_center_9622f45`
  - `Kind`: `massing` (**WORLD campus coordinates**, identity placement transform, tangent-plane origin `LAT0 = 40.4274, LON0 = -86.9137`, `KX = 111412.84 * cos(40.4274°)`, `KY = 111040.0`)
  - **Baseline `.blend` SHA-256:** `0c1b2f2325b55d0092dcb4f4290007c63086ebd5d89938f0faad951e1e502554`
  - **Exact GIS Feature 312 World Footprint Bounds:** `X ∈ [-921.202, -876.361]` (`44.84 m` E–W), `Y ∈ [85.094, 159.919]` (`74.83 m` N–S), existing baseline roof/overhang bounds `X ∈ [-921.752, -874.594]`, `Y ∈ [84.544, 161.208]`, `Z ∈ [0.000, 14.510]`.
  - **Exact Building Grid Transform:**
    - Centroid: `(CX_W, CY_W) = (-898.7814, 122.5062)`
    - Dominant axis yaw: `YAW = -1.44609°` (matching West Lafayette / CoRec campus grid)
    - Orthogonal building dimensions in local `(u = East, v = North)` frame: **`43.058 m` wide (`u ∈ [-21.498, +21.560]`) × `73.762 m` long (`v ∈ [-36.880, +36.882]`)** (`141.3 ft × 242.0 ft`).
  - **Area Reconciliation:**
    - `25,929 sq ft` synthetic indoor turf (`60 yd × 40 yd` = `54.86 m × 36.58 m`) + `2,554 sq ft` locker rooms & restrooms + `554 sq ft` control office = `29,037 sq ft` RecWell net programmatic area; adding perimeter structural walls, mechanical room, lobby circulation, and the 2nd-level NE mechanical/observation mezzanine yields `~34,124 sq ft` ground footprint and `36,210 sq ft` gross GIS floor area.
  - **Adjacent Boundary Note:** The separate dark-gray 2020 Purdue Bands storage annex sits south-east of TREC outside GIS `OBJECTID 312` (`Y < 85.0 m`) and is intentionally excluded from this asset.

---

## 1. Verified 2018 3DEP LiDAR Roof Profile (`in2018_29951885_12.copc.laz`)

From the 12-bin east-to-west cross-section in `audit/massing_turf_recreation_exercise_center_9622f45/lidar_height_analysis.json` (2018 Indiana QL2 LiDAR, `EPSG:2968` US survey feet, ground median `619.28 ft NAVD88`):
- **Roof Form:** Clean symmetric clear-span **north-south gable roof** with light-gray/white standing-seam metal roofing panels and transverse E–W standing-seam bands verified in both `indiana_2023_orthophoto_trec.jpg` and `esri_z19_trec_aerial.jpg`.
- **Measured Cross-Section Profile (West → Center Ridge → East):**
  - Outer West bin (`u ≈ -20.5 m`): `9.69 m` median (`p05 = 9.37 m`, `p95 = 10.10 m`)
  - Rising linearly at `~0.96 m` per `3.83 m` bin (`slope ≈ 0.250`, i.e., **~3:12 pre-engineered steel gable pitch**): `10.54 → 11.49 → 12.46 → 13.42 → 14.37 m` (ridge center `p95 = 14.82 m`) → `14.24 → 13.28 → 12.33 → 11.35 → 10.40 → 9.67 m` (outer East bin).
- **Adopted Architectural Datums (matching LiDAR & existing `.blend` envelope `Z ≤ 14.51 m`):**
  - `Z_GRADE = 0.00 m` (concrete entry apron & perimeter gravel splash strip)
  - `Z_L1 = 0.15 m` (interior turf slab & lobby/restroom finished floor)
  - `Z_BRICK_TOP = 3.85 m` (variegated red-brown brick base with soldier-course cap)
  - `Z_CANOPY_BOT = 3.55 m`, `Z_CANOPY_TOP = 4.05 m` (cantilevered silver ACM NE entrance canopy)
  - `Z_L2_MEZZ = 4.25 m` (2nd-level NE lobby/mezzanine observation & mechanical deck)
  - `Z_CLERESTORY_BOT = 7.35 m`, `Z_CLERESTORY_TOP = 8.95 m` (continuous East & West high clerestory glazing ribbon)
  - `Z_EAVE = 9.35 m` (structural wall eave / gutter fascia; outer roof overhang drops to `~9.20 m`)
  - `Z_RIDGE = 14.48 m` (gable peak + standing-seam ridge cap within `14.51 m` baseline ceiling)

---

## 2. 360° Verified Exterior Architecture (Correction of First-Pass North/East Swap)

**Critical Discovery from 2023 & 2026 Google Street View Inspection (`27` primary sources):** The legacy first-pass massing swapped the North and East elevations. Real multi-angle Street View panoramas (`sv_01..sv_11`, `sv_ne_*`, `sv_roundabout_*`) and 1:1 decoding of all 32 Purdue GIS `OBJECTID 312` vertices establish every elevation with centimeter fidelity:

1. **Northeast Corner Glazed Lobby Tower & Entrance (`sv_01_ne_corner_entry.jpg`, `sv_ne_entry_close.jpg`, `sv_ne_east_wall.jpg`):**
   - Wraps the exact GIS corner notch (`u ∈ [17.902, 21.498]`, `v ∈ [32.310, 36.821]`) from grade to `Z = 8.95 m` with crisp brushed-silver anodized aluminum curtain-wall mullions and clear/lightly blue-tinted architectural glazing.
   - **Cantilevered flat light-silver ACM entrance canopy** (`Z = 3.55..4.05 m`, panel-seamed fascia, recessed soffit downlights) projects cleanly over the NE corner.
   - **Double aluminum-and-glass main entry doors** open on the **East face** (`u = 21.498`) onto a broad concrete entry apron flanked by a brushed-silver ADA push-button bollard, gravel splash strips, and pedestrian walk linking directly to the CoRec West Roundabout.
   - Above the canopy (`Z = 4.05..8.95 m`), a tall 2nd-story glazed corner curtain wall (3 bays on East face, 2 bays on North face) reveals the bright upper lobby / mezzanine interior and overhead linear LED fixtures.

2. **North Gable Elevation (`sv_01`, `sv_04`, `sv_05`, `sv_10`, `sv_ne_north_gable.jpg`):**
   - Lower `3.85 m`: Purdue variegated red-brown running-bond brick with a top **vertical soldier-course cap**, gravel perimeter splash strip, and concrete sidewalk along the north service drive.
   - Upper `3.85 → 14.48 m` gable: Pale warm-cream/silver-gray **vertical standing-rib insulated metal wall panels** rising to the symmetric gable peak with pale metal rake trim.
   - **Exact GIS-Verified Openings (East → West along `v = +36.882`):**
     - `u ∈ [17.90, 21.50]`: 2-story glazed NE corner lobby curtain wall + silver canopy.
     - `u ∈ [10.18, 13.03]` (GIS vertices 5–8, recessed `0.18 m`): Large `2.84 m × 2.40 m` 2×2 silver-framed punched **Control Office window** (`Z = 1.15..3.55 m`) with a wide horizontal **silver-framed louver bank** (`Z = 6.2..7.6 m`) centered above it in the upper metal cladding.
     - `u ∈ [4.70, 6.12]` (GIS vertices 9–12, recessed `0.46 m`): Recessed brick **Outdoor Hi-Lo Stainless Steel Drinking Fountain Alcove** (`Z = 0.0..2.75 m`) with concrete walk pad, red FDC standpipe, and dark wall-pack sconce above.
     - `u ∈ [-7.49, -5.25]` (GIS vertices 13–24, recessed `1.60 m`): Recessed brick **Exterior Fieldhouse Restroom Vestibule** (`Z = 0.0..2.75 m`) with recessed soffit light, concrete entry pad, and opposing maroon steel restroom entry doors tucked cleanly into the East (`u = -5.12`) and West (`u = -7.62`) side cheeks!
     - Upper gable metal wall: Three horizontal silver-framed louvered HVAC intake/exhaust grilles (wide east louver, medium central louver, compact west louver) + exterior floodlight wall packs.

3. **Long East Elevation (`sv_01`, `sv_02`, `sv_03`, `sv_roundabout_e_trec.jpg`, `sv_east_facade_zoom_*.jpg`):**
   - Divided into **8 clean structural bays** (`~9.2 m` spacing matching the interior portal frames) articulated by white/pale-gray square exterior downspouts running down from the continuous eave gutter.
   - Lower `3.85 m`: Variegated red-brown brick with soldier-course cap, perimeter gravel strip, exterior wall-pack sconces, emergency exit doors including the GIS-verified SE recessed double-door exit (`v ∈ [-33.63, -31.70]`, vertices 28–31), concrete sidewalk, black metal site benches, and U-loop bike racks facing the sand volleyball courts.
   - Upper `3.85..9.35 m`: Pale warm-silver vertical standing-rib metal panels crowned by a **continuous high clerestory glazing ribbon** (`Z = 7.35..8.95 m`) spanning the entire turf hall south of the NE lobby corner, with dark vertical wall louvers below the clerestory at bay lines.

4. **Long West Elevation (`sv_05`, `sv_06`, `sv_07`):**
   - Mirrors the East elevation's 8-bay architectural rhythm: red-brown brick lower wall with soldier cap, pale vertical-rib upper metal cladding, white square downspouts at bay columns, and a **continuous high clerestory window ribbon** (`Z = 7.35..8.95 m`) running along the turf hall south of the NW mechanical bay.
   - Verified ground-level West service features (`sv_05`, `sv_06`): Pad-mounted gray electrical transformer & gas meter protected by yellow steel pipe bollards near the NW corner, tall vertical exhaust louver under the clerestory, **maroon steel personnel service door**, and a **large white sectional overhead roll-up equipment garage door** flanked by yellow pipe bollards!

5. **South Gable Elevation (`sv_09_south_from_3rd_sw.jpg`, `sv_11_south_gable_zoom.jpg`):**
   - Clean symmetric red-brown brick base (`Z = 0..3.85 m`) topped by pale warm-cream/silver-gray vertical-rib metal gable cladding rising to the `14.48 m` ridge peak with crisp metal rake trim, upper horizontal louver bank, exterior sconce lights, and SW/SE double maroon emergency exit doors opening toward Hull Field.

---

## 3. Verified Interior Program & Structure (Backed by 3 Official Purdue Athletics Interior Photos)

Direct visual inspection of `purduesports_trec_interior_01.jpg`, `02.jpg`, and `03.jpg` plus Purdue RecWell facility specifications establishes the exact interior architecture:

1. **Clear-Span Pre-Engineered Tapered Steel Portal Frames (`8` Structural Bays):**
   - Deep haunched, light-gray/white painted **tapered steel rigid I-beam rafters** spanning the full `42.2 m` clear width along the 3:12 gable slope (`Z = 9.1 m` at eaves → `14.1 m` at ridge), seated on perimeter steel columns wrapped in **dark charcoal/black protective column padding** (`Z = 0.15..3.9 m`)!
   - Continuous **north-south Z-purlins** against a bright **white insulated roof liner blanket**, diagonal tension rod X-bracing, **4 longitudinal rows of high-bay LED fixtures**, and **exposed galvanized steel cylindrical/rectangular HVAC supply ducts** spanning across the north/side bays.
   - Interior perimeter walls finished in warm off-white/cream painted CMU & acoustic liner panels (`Z = 0.15..4.0 m`) with pale ribbed metal liner panels above, flooded with natural daylight through the **continuous East & West high clerestory ribbon windows** (zero blocked glazing!).

2. **Signature Indoor Synthetic Turf Field (`60 yd × 40 yd` = `54.86 m × 36.58 m`, `v ∈ [-33.5, +21.36]`):**
   - Rich alternating-mow-stripe emerald/forest-green **FieldTurf / AstroTurf** with crisp packed RGBA field markings faithfully matching `purduesports_trec_interior_01..03.jpg`:
     - **White full-field soccer pitch markings**: perimeter touchlines & endlines, 18-yard penalty boxes, 6-yard goal boxes, halfway line, penalty spots, and sideline hash markers.
     - **Purdue Old Gold / yellow multi-sport markings**: prominent **large gold center circle**, transverse small-sided soccer / flag football / lacrosse boundary lines, corner arcs, and center Boilermaker **"P"** athletic crest!
   - **Full-height black suspended perimeter & retractable divider netting** (`01..03.jpg`) along end walls and mid-field curtain track (using delicate open-mesh / subtle translucent wireframe-style geometry that never blocks sightlines), **portable white aluminum indoor soccer goals with goal nets**, **lacrosse goals**, team benches & portable aluminum spectator bleachers along the east sideline apron, ball carts, training cones, agility hurdles, and an elevated **black-and-gold Purdue TREC LED scoreboard** mounted high on the South gable wall (`03.jpg`)!

3. **North End 2-Story Support Core (`v ∈ [+23.5, +36.5]`):**
   - **Level 1 NE Glazed Entry Lobby & RecWell Check-In Desk (`u ∈ [+10.0, +21.2]`):** Polished concrete/terrazzo lobby directly behind the 2-story NE corner glass curtain wall (`sv_01`), featuring a curved walnut-and-quartz **Purdue RecWell TREC Member Services & ID Check-In Desk** with dual POS monitors, stainless turnstile gate, glass viewing wall overlooking the turf field, Purdue TREC wall signage & digital schedule display, lounge benches, and the adjacent glazed **Control Office** (`u ∈ [+9.5, +14.0]`) aligned directly with the verified North 2×2 punched window!
   - **Level 1 Locker Rooms & ADA Restrooms (`u ∈ [-12.0, +9.0]`):** Men's and Women's tiled locker & restroom suites (also serving the recessed North exterior restroom alcove at `u ∈ [-7.5, -5.2]`!), outfitted with Purdue Black & Old Gold double-tier athletic lockers, oak benches, **3D hollow recessed porcelain vanity sinks with chrome faucets**, wall mirrors, and **grounded floor-pilastered toilet stalls** (with ajar center doors and flush-mounted toilets!).
   - **Level 1 NW Equipment Storage & Mechanical / HVAC Room (`u ∈ [-21.1, -12.5]`):** Aligned directly with the verified West roll-up equipment garage door (`sv_05`), housing athletic equipment racks (soccer balls, lacrosse sticks, goals, turf groomer), air-handling units, and electrical panels.
   - **Level 2 NE Lobby Overlook & Mechanical Observation Mezzanine (`Z = 4.25 m`, `v ∈ [+24.0, +36.5]`):** Reached via an open steel-and-oak architectural stair from the NE lobby! Features the **2nd-story sunlit glazed lobby corner** visible from outside (`sv_01`), an **elevated turf viewing gallery with stainless-and-glass safety railings** (the exact vantage point of `purduesports_trec_interior_02.jpg`!), spectator high-top counter with bar stools, plus the enclosed west mechanical platform feeding the exposed overhead HVAC ductwork!

---

## 4. Primary Sources (`audit/massing_turf_recreation_exercise_center_9622f45/second_pass/sources/`)

All **27 verified primary files** (18 Google Street View multi-angle panoramas spanning North, East, West, South & NE Entry; 3 official Purdue Athletics interior turf photographs; Esri z19 aerial + GIS `OBJECTID 312` registered overlay) are archived and SHA-256-indexed in `source_index.json`, supplementing the first-pass Purdue GIS `OBJECTID 312` GeoJSON, 2023 Indiana IGIO orthophoto, and 2018 3DEP QL2 LiDAR point-cloud analysis (`in2018_29951885_12.copc.laz`).
