# Rank 170: Veterinary Medicine Isolation Facility (VMIF) — Second-Pass Research & Architectural Dossier

- **Asset ID**: `massing_veterinary_medicine_isolation_facility_66d1305`
- **Building Name**: Veterinary Medicine Isolation Facility (VMIF) / Large Animal Isolation Unit
- **Purdue Building Number / Abbreviation**: `1419` / `VMIF` (`4000-WADM-1419`)
- **Campus Address**: 402 S. University Street (south of Harrison Street / east-southeast of the Willie M. Reed Animal Disease Diagnostic Laboratory and Lynn Hall of Veterinary Medicine, West Lafayette, IN 47907; Purdue campus map grid G10)
- **Construction / Occupancy**: Construction began August 2003; completed December 2004; formally opened January 2005 ($2.2 million)
- **Stories**: Single-story (`NUM_LEVELS = 1`, `CountOfFLO = 1`)
- **Documented Floor Area**: `5,324 sq ft` (`494.6 m²`, Purdue Facilities Inventory & Purdue Libraries Campus Buildings database); `5,740 sq ft` gross (Purdue News Service, Jan 12, 2005); exact projected Purdue GIS polygon ring area `491.25 m²` (`5,287.8 sq ft`)

---

## 1. Exact Geospatial Contract & Campus World Coordinate Restoration

### 1.1 Coordinate Restoration (Fixing First-Pass Local-Origin Shift)
- `modular/manifest.json` registers `massing_veterinary_medicine_isolation_facility_66d1305` with:
  - `kind`: `"massing"`
  - `placement_transform`: `"identity; object coordinates retained in campus world space"`
  - `bounds_world_m`: `[[-140.9467, -98.6517], [-1054.1471, -1033.5492], [0.0, 16.0]]`
- The prior first-pass script (`build_massing_veterinary_medicine_isolation_facility_66d1305.py`) erroneously shifted the projected Purdue GIS polygon to local `(0, 0)` around its centroid (`[-120.0253, -1042.3516]`) and left preview cameras and studio lights in the saved `.blend`.
- **Second-pass restoration**: All geometry is built directly in **campus world coordinates** on the exact Purdue GIS BuildingShapesZip4 polygon (`BLDG_ABBR = 'VMIF'`, `GlobalID = {3F2DAB32-C1BF-4A2B-8C89-4AB9BA50A014}`, historically referenced as FID 78 in the 2026-10-22 repository snapshot and currently FID 237 on the live Purdue ArcGIS FeatureServer), using the project's documented tangent-plane projection (`lat0 = 40.4274`, `lon0 = -86.9137`, `mxlon = 111412.84 * cos(lat0) = 84810.604165 m/deg`, `mlat = 111040.0 m/deg`):
  - Exact world footprint X bounds: **`[-138.3575, -101.0387] m`** (width `37.32 m`, centered at `-119.70 m`, cleanly inside manifest `[-140.95, -98.65]`)
  - Exact world footprint Y bounds: **`[-1054.0372, -1033.4758] m`** (depth `20.56 m`, centered at `-1043.76 m`, matching manifest `[-1054.15, -1033.55]`)
  - Finished exterior grade: **`Z = 0.00 m`**
- Exact Blender asset contract:
  - Scene: `Building_massing_veterinary_medicine_isolation_facility_66d1305`
  - Collection: `Asset_massing_veterinary_medicine_isolation_facility_66d1305` (sole collection in file)
  - Root Empty: `AssetRoot_massing_veterinary_medicine_isolation_facility_66d1305` at `(0, 0, 0)`
  - Zero cameras, zero stray studio lights, zero font objects, zero external fonts/images/libraries.

### 1.2 Exact 12-Vertex Orthogonal Cruciform Footprint (CCW)
Origin `OX = -138.357527`, `OY = -1046.114271` (SW corner of West wing), principal east-west axis rotation **`THETA = -1.1735°`** (`-0.0204814 rad`):

| Vertex | World `(X, Y)` m | Local `(u, v)` m | Architectural Feature |
|---|---:|---:|---|
| `v00` | `(-138.3575, -1046.1143)` | `(0.000, 0.000)` | West wing SW corner |
| `v01` | `(-126.4904, -1046.3573)` | `(11.870, 0.000)` | SW re-entrant junction (West wing / South mechanical wing) |
| `v02` | `(-126.6431, -1053.8234)` | `(11.870, -7.468)` | South mechanical wing SW corner |
| `v03` | `(-116.2066, -1054.0372)` | `(22.308, -7.468)` | South mechanical wing SE corner |
| `v04` | `(-116.0539, -1046.5711)` | `(22.308, 0.000)` | SE re-entrant junction (South wing / East stall wing) |
| `v05` | `(-101.2525, -1046.8743)` | `(37.113, 0.000)` | East stall wing SE corner |
| `v06` | `(-101.0387, -1036.4190)` | `(37.113, 10.457)` | East stall wing NE corner |
| `v07` | `(-115.8400, -1036.1158)` | `(22.308, 10.457)` | NE re-entrant junction (East wing / North entry wing) |
| `v08` | `(-115.7905, -1033.6895)` | `(22.308, 12.884)` | North staff/office wing NE corner |
| `v09` | `(-126.2269, -1033.4758)` | `(11.870, 12.884)` | North staff/office wing NW corner |
| `v10` | `(-126.2768, -1035.9137)` | `(11.870, 10.446)` | NW re-entrant junction (North wing / West wing) |
| `v11` | `(-138.1439, -1035.6706)` | `(0.000, 10.446)` | West wing NW corner |

**Key Dimensional Match**:
- Main E–W wing width: **`10.45 m` (`34.3 ft`)** = two `12 ft` (`3.66 m`) isolation stalls flanking a `2.45 m` (`8.0 ft`) central bio-security viewing & animal corridor plus masonry walls (`0.34 + 3.55 + 0.14 + 2.39 + 0.14 + 3.55 + 0.34 = 10.45 m`).
- East wing length: **`14.804 m` (`48.57 ft`)** = **four `12 ft` (`3.658 m`) stall modules** (`4 × 3.658 = 14.63 m` + `0.17 m` east half-wall = `14.80 m`), confirming 4 North stalls + 4 South stalls = **8 stalls** in the East wing!
- West wing (`11.87 m × 10.45 m`) directly faces the paved truck/horse-trailer unloading pad visible in Esri World Imagery.
- North projection (`10.44 m × 2.44 m` projection, `6.13 m` depth to corridor) houses the dedicated staff bio-security entry airlock, shower/ADA restroom, and clinician 24/7 video monitoring office.
- South projection (`10.44 m × 7.47 m` projection, `11.17 m` depth to corridor) houses the large negative-pressure HEPA/HVAC mechanical plant directly beneath the central rooftop air-handling cluster.

---

## 2. Primary Visual & Archival Evidence

1. **Esri World Imagery Level-19 Aerial Mosaic (`esri_vmif_mosaic.png`, tiles `19/197686..197687/135564..135565`)**:
   - Confirms exact cruciform roof plan matching the Purdue GIS 12-vertex ring.
   - **Distinctive Roof Architecture**: The West arm and East arm feature a **light-grey standing-seam metal sloped mansard/hip skirt** wrapping their outer eaves (with crisp diagonal hip ridges at the SW, NW, SE, NE corners), framing a **recessed white low-slope membrane flat roof well**. The North and South projections have flat white membrane roofs with dark metal parapet coping flush with the central roof well.
   - **Rooftop Mechanical Plant**: A major dark/metallic **rooftop HEPA/exhaust AHU equipment cluster** sits centered over the South mechanical projection junction (`u ≈ 15..19, v ≈ 0..5`), feeding a **longitudinal galvanized rooftop duct/piping chase** running east and west down the centerline of the roof well, with a secondary east exhaust fan/HEPA cluster serving the stall ward.
   - **Site Apron & Receiving Bay**: Immediately west of the West facade is a broad concrete driveway with a parked pickup truck and long horse/livestock trailer and a dedicated square concrete loading/unloading pad aligned with the center of the West facade. South of the South wing is a concrete service pad with utility enclosures.
   - **Height Calibration**: GIS `Extrution = 12` (12 ft = `3.66 m` masonry eave height) + sloped metal mansard rising to `4.65 m` (`15.25 ft`) matches the ~`4.5–5.0 m` winter/leaf-off north shadow cast in the Esri aerial tile.
2. **Purdue News Service Opening Article (Jan 12, 2005, Michel Levy) & Official Interior Photograph (`vet_isolation_2005_interior.jpg`)**:
   - Documents a detached, standalone bio-containment unit ($2.2M, 5,740 sq ft gross) built to isolate large animals suspected of contagious diseases (*Salmonella*, equine herpesvirus, *Streptococcus equi*/strangles) with zero shared entrances with the main Veterinary Teaching Hospital.
   - Documents **eight 12×12-foot negative-pressure isolation stalls** (7 equine + 1 specially configured for cattle with restraint stock/chute), each with independent air-conditioning/ventilation and negative-pressure air handling from an extensive mechanical room.
   - Documents **corridor viewing windows** and **protocol notices** on stall doors, **24/7 split-screen video monitoring** for clinicians, **biosecurity gowning/gloving/boot-cover airlock**, **treatment/exam area**, **sterilization/washdown room**, **storage**, and **clinician office**.
   - **Interior Photograph Analysis (`vet_isolation_2005_interior.jpg`)**: Shows warm **cream-painted running-bond concrete masonry (CMU) sanitary walls**, **cream-white tubular steel stall/exam stock framing with dark charcoal-black rubber/HDPE kickboard panels**, **brushed anodized aluminum/stainless hollow-metal observation window & door frames** recessed cleanly into CMU, wall-mounted light-grey tambour medical supply cabinets, a **red rolling steel veterinary endoscopy/monitor cart** with diagnostic display, wall intercom phone box, and stainless wash basin/counter.

---

## 3. Architectural Design Specification (`revision_r01`)

### 3.1 Vertical Datums
- `Z_BASE = -0.25 m`: Foundation apron skirt below grade
- `Z_GRADE = 0.00 m`: Exterior campus ground & concrete receiving/entry aprons
- `Z_FLR = 0.15 m`: Interior sealed epoxy/concrete slab (continuous interior floor datum)
- `Z_CLG = 3.55 m`: Interior sanitary acoustic/vapor-tight ceiling plane (`3.40 m` clear height)
- `Z_EAVE = 3.65 m`: Exterior masonry wall top & standing-seam mansard soffit (`12.0 ft`)
- `Z_ROOF = 4.25 m`: Recessed white TPO/membrane roof deck (with roof hatch & scuppers)
- `Z_PARAPET = 4.65 m`: Top of sloped standing-seam metal mansard ridge & N/S parapet coping (`4.55 m` on N/S projections)
- `Z_MECH_TOP = 5.95 m`: Top of rooftop HEPA/exhaust stacks on curbs

### 3.2 Exterior Architectural Program
- **Masonry Envelope**: Institutional Purdue warm split-face buff-tan CMU upper walls, warm red-tan institutional brick lower wainscot base (`Z = 0.00..0.95 m`) capped by a projecting smooth buff Indiana limestone water-table sill band (`Z = 0.95..1.08 m`), precast limestone window headers/lintels, and masonry corner pilasters.
- **Roofs**: Authentic aerial-matched **sloped silver-grey standing-seam metal hipped mansard skirt** around the West and East wings (with real 3D standing-seam ribs and corner hip caps!), flat white TPO membrane central roof well (`Z = 4.25 m`), North & South flat-roofed projections with crisp dark-bronze parapet coping, roof access hatch, perimeter scuppers & galvanized downspouts, longitudinal E–W rooftop galvanized duct chase on pipe supports, and **2 detailed rooftop negative-pressure HEPA/HVAC AHU clusters** on curbs with louvered intakes, exhaust fan cowls, and insulated supply/return risers.
- **West Large-Animal Receiving Bay (`u = 0.00`)**: Recessed 3.20 m × 3.00 m sectional overhead insulated galvanized steel animal receiving door with upper vision glazing lites, heavy rubber dock bumpers, concrete loading apron ramp grading to `Z = 0.00`, 4 safety-yellow steel protective bollards, exterior vapor-tight gooseneck wall pack lights, and overhead metal canopy.
- **North Bio-Security Staff Entrance (`v = 12.884`)**: Recessed glazed commercial hollow-metal staff entry door with sidelight and transom looking cleanly into the lit gowning airlock, protective cantilevered metal entry canopy, concrete stoop, card-reader pedestal, exterior wall sconces, and crisp 3D extruded metallic signage (`VETERINARY MEDICINE ISOLATION FACILITY` + `VMIF` plaque — converted from Blender built-in font to clean mesh, zero font datablocks retained).
- **Exterior Windows & Louvers (0 Blocked Glazing)**: Clerestory/daylight observation windows into the Clinician Office (North), Treatment/Exam Room (North/West), Sterilization Room (North), East Corridor Exit (East), and architectural aluminum intake/exhaust mechanical louvers & double steel service doors on the South Mechanical Wing.

### 3.3 Complete Interior Program (Zero Empty Rooms, Zero Exposed Exterior Masonry)
All interior walls use washable warm-cream painted sanitary CMU (matching the 2005 photo) or glazed ceramic subway tile in wet/restroom areas; ceilings use crisp sanitary white acoustic/epoxy panels with physical recessed vapor-tight LED troffers paired with invisible Cycles AREA lights (`visible_camera = visible_glossy = visible_transmission = False`).

1. **Central Bio-Security Viewing & Equine Alley (`u = 0.34..36.77, v = 3.98..6.47`)**: Speckled sage-grey non-slip epoxy drainage floor, recessed stainless floor drains, yellow-bordered disinfectant footbath mats at every stall threshold, biosecurity protocol wall boards, washdown hose reel, and continuous sightlines through all 8 stall observation windows.
2. **Eight 12×12 ft Negative-Pressure Isolation Stalls (East Wing, `u = 22.31..36.77`)**:
   - **Stalls 1–4 (North Bank)** & **Stalls 5–7 (South Bank)**: Equine bio-containment stalls — heavy cream-steel/dark-kickboard sliding bio-containment stall doors with upper glazed vision lites & red/white biosecurity protocol clipboards, corridor observation viewing windows in brushed stainless frames, cushioned interlocking black rubber stall floor mats with center brass/stainless floor drain, corner stainless automatic waterer & wall-mounted hay feeder rack, tie rings, high negative-pressure exhaust duct hoods, and vapor-tight stall ceiling lights.
   - **Stall 8 (SE Corner, `u = 33.15..36.77, v = 0.34..3.84`)**: Dedicated **Cattle Isolation Stall** featuring a heavy galvanized/cream tubular steel **cattle restraint chute / squeeze stock** with headgate, side access gates, rear blocking bar, heavy rubber flooring, feed bunk, and waterer.
3. **Large-Animal Treatment & Exam Suite (NW West Wing, `u = 0.34..7.40, v = 6.61..10.11`)**: Directly inspired by the 2005 Purdue News photo — cream tubular-steel equine examination stocks with black rubber kickboards, rolling red steel veterinary endoscopy/monitor cart with illuminated diagnostic screen, stainless surgical/exam instrument table, wall-mounted light-grey tambour medical supply cabinets, stainless scrub wash sink, wall intercom phone box, and sharps/biohazard bins.
4. **Central Sterilization, Autoclave & Washroom (`u = 7.54..11.87, v = 6.61..10.11`)**: Commercial horizontal stainless steam autoclave sterilizer on heavy stand, stainless double washdown sink with gooseneck faucet, instrument drying rack, sealed chemical disinfectant cabinet, and stainless prep bench.
5. **Feed, Bedding & Equipment Storage (`u = 0.34..6.80, v = 0.34..3.84`)**: Heavy galvanized storage racking stocked with bagged wood-shavings bedding and golden hay bales, stainless sealed grain/feed bins, equine muck cart/wheelbarrow, and PPE supply shelving.
6. **Bio-Security Laundry & Decontamination Utility (`u = 6.94..11.87, v = 0.34..3.84`)**: Commercial stainless washer-extractor, pass-through dryer, folding counter, deep janitorial mop sink, and biohazard linen hampers.
7. **Staff Biosecurity Entrance Airlock & Gowning/Locker Room (`u = 12.21..16.20, v = 6.61..12.54`)**: Clean/dirty airlock bench, bank of full-height stainless steel staff lockers, disposable isolation gown/glove/boot-cover dispensing rack, hands-free stainless scrub sink, and disinfectant boot-wash basin.
8. **Staff Shower & Complete ADA Restroom (`u = 16.34..18.90, v = 6.61..12.54`)**: Hinged flush wood/laminate interior door, ceramic tiled wet floor & subway-tile wainscot, walk-in decontamination shower stall with chrome shower head & curtain rod, sculpted porcelain ADA toilet with stainless grab bars, vanity counter with **recessed porcelain sink basin & arched chrome faucet**, framed mirror, soap & paper towel dispensers.
9. **Clinician & 24/7 Video Monitoring Office (`u = 19.04..21.97, v = 6.61..12.54`)**: Natural daylight from North exterior windows, clinician L-desk with ergonomic 5-star caster chair, **dual-monitor 24/7 split-screen stall video surveillance console** (showing 8-stall telemetry grid), wall-mounted biosecurity status whiteboard, bookcase with veterinary reference binders, and lateral filing cabinet.
10. **Negative-Pressure HEPA / HVAC Mechanical Plant (`u = 12.21..21.97, v = -7.13..3.84`)**: Four large insulated galvanized/enamel dedicated **Negative-Pressure Air-Handling Units (AHUs)** with **HEPA bag-in/bag-out filter banks**, vertical duct risers to the rooftop chase, overhead insulated supply/exhaust duct manifolds, twin hot-water boilers, red/blue hydronic piping, electrical switchgear & BMS negative-pressure differential control cabinets with status gauges, and floor trench drains.
