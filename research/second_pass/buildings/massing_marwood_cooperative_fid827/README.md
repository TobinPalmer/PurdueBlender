# Marwood Cooperative (`massing_marwood_cooperative_fid827`) — Second-Pass Research Dossier

## 1. Building Identity & Manifest Contract
- **Official Name:** Marwood Cooperative (Purdue Cooperative Council men's cooperative house; historically founded 1936 / Jan 1, 1937 as *Marstellar Cooperative* at Marstellar & Wood Streets, combining the two street names into *Marwood*).
- **Address:** 136 Littleton Street, West Lafayette, IN 47906 (Tippecanoe County parcel `79-07-20-304-004.000-026`, corroborated by Purdue GIS `FID=827` and City of West Lafayette 2024 permit records; two doors south of Gemini Cooperative at 142 Littleton St).
- **Purdue GIS Attributes (`FID=827`):** `BUILDING_N=Marwood`, `BLDG_ABBR=SOM`, `OWNER=COOP`, `ADDRESS=136 Littleton St`, `NUM_LEVELS=1` (1.5-story historic Tudor Revival residence with raised brick basement and 1-story flat-roof north addition), `Shape__Area=668.266 m²` (Web Mercator), projected campus-local area **`386.612 m²`**, perimeter **`93.983 m`**, 12 unique vertices.
- **Resident Capacity & Pillars:** ~26 undergraduate men; cooperative core pillars of *Academics, Athletics, and Brotherhood*.
- **Manifest Metadata (`modular/manifest.json`):**
  - `id`: `massing_marwood_cooperative_fid827`
  - `kind`: `massing` (**WORLD CAMPUS COORDINATES** — identity placement in `purdue_campus_master.blend`, NOT local `(0, 0, 0)`!)
  - `file`: `modular/buildings/massing_marwood_cooperative_fid827.blend`
  - `scene`: `Building_massing_marwood_cooperative_fid827`
  - `collection`: `Asset_massing_marwood_cooperative_fid827`
  - `root_empty`: `AssetRoot_massing_marwood_cooperative_fid827` at `(0.0, 0.0, 0.0)` parenting all world-space meshes and invisible interior AREA lights.

---

## 2. Verified Primary Visual & Geospatial Sources
All sources are archived locally under `audit/massing_marwood_cooperative_fid827/second_pass/sources/`:
1. **Purdue Campus GIS Polygon (`fid827_4326.json`):** Exact 12-vertex EPSG:4326 footprint ring converted via the PurdueMap campus transform `X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0`.
   - World bounds: `X = [783.3857, 807.6787]`, `Y = [-460.2064, -429.0747]` (`24.293 m × 31.132 m`).
2. **Esri World Imagery z19 Aerial & GIS Polygon Overlay (`esri_aerial_marwood_crop.jpg`, `esri_aerial_gis_overlay.jpg`):**
   - **Critical Orientation Discovery:** Overlaying the 12 GIS vertices onto the high-resolution Esri z19 aerial proves unambiguously that the **main front facade faces WEST-NORTHWEST (`V10 -> V11`, `29.550 m` long, bearing `+65.86°` SSW→NNE)** overlooking the concrete/gravel parking pad and Littleton Street approach, while the **rear yard & articulated cross-gable wings (`V1..V7`) face EAST-SOUTHEAST** toward the wooded lawn! (The legacy first-pass model mistakenly placed a single uniform gable roof over the whole footprint and faced the front gable eastward.)
   - **Aerial Roof & Massing Confirmation:**
     - **North Addition (`V11–V00–V01`, ~`9.0 m × 13.3 m`):** Bright **white flat membrane roof** (1-story addition) flush with the parking lot on the north end (`V11`).
     - **Main 1.5-Story Tudor Core (`V10–V11` south 20.7 m × `11.35 m` deep):** Dark chocolate-brown architectural shingle **hipped roof** with its main ridge running SSW–NNE, **hipped cleanly at the SSW end (`V10–V09–V08–V07`)**, intersected by:
       - **Projecting WNW Front Steep Cross-Gable** (right south of the flat-roof addition),
       - **Projecting ESE Rear NE Cross-Gable Wing (`V01–V02–V03–V04`, `5.93 m` wide × `3.45 m` deep)**,
       - **Recessed ESE Center Rear Bay (`V04–V05`, `7.50 m` wide)**,
       - **Projecting ESE Rear SE Cross-Gable Wing (`V05–V06–V07`, `5.14 m` wide × `2.99 m` deep)**,
       - **White-capped Dark-Brick Chimney** rising on the main ridge just south of the front gable (casting a clear shadow on the aerial and matching the front photograph!).
3. **Official Front Elevation Photographs (`official_house_front_photo.jpg`, `gallery_01.jpg` [4032×3024], `gallery_04.jpg`, `gallery_06.jpeg`):**
   - **`official_house_front_photo.jpg`:** Full WNW front facade from parking pad (left/north) to SSW hipped corner (right/south).
   - **`gallery_01.jpg`:** 4032×3024 ultra-sharp closeup of the front steep gable, arched `"MARWOOD"` lettering over curved underline bar, 2F & 1F dark-brick quoined wood casement windows, corbeled timber window-box shelf, stepped bargeboard corbels, aluminum flagpole flying a U.S. flag, arched-top plank wood front door, and cream painted horizontal siding/block on the North flat-roof addition.
   - **`gallery_06.jpeg`:** Close-up of the running-bond dark-brick front terrace wall, weathered limestone coping, heavy scrolled dark-brown porch canopy bracket, square cream half-timbered frieze panels, brick window quoins, and official white Marwood Cooperative flag (`MW` + red `PU` shield).
   - **`gallery_02.png`:** Official Marwood Phoenix/Crest emblem (used for interior brotherhood heritage artwork).
4. **USGS 3DEP Bare-Earth Elevation (`lidar_elevation_samples.json`):** Centroid bare-earth elevation `173.892 m` NAVD88 (1 m resolution).

---

## 3. Exact House-Aligned Coordinate Frame `(u, v, z)`
Anchored directly to GIS vertex **`V10 = (783.3857, -456.0404)`**:
- **`+v` axis (SSW → NNE along WNW front facade `V10 → V11`):** unit vector `(0.408961, 0.912552)`, length `29.550 m` (`65.860°`).
- **`+u` axis (WNW → ESE inward into house):** unit vector `(0.912552, -0.408961)` (`-24.140°`).

| Vertex | `u` (m, ESE) | `v` (m, NNE) | Role in Architecture |
|---|---:|---:|---|
| `V10` | `0.000` | `0.000` | SSW Front Corner (Right brick terrace / hipped corner) |
| `V11` | `0.000` | `29.550` | NNW Corner (North flat-roof addition front-left) |
| `V00` | `13.112` | `30.143` | NNE Corner (North flat-roof addition rear-left) |
| `V01` | `13.535` | `20.653` | Seam between North flat-roof addition & Rear NE wing |
| `V02` | `15.100` | `20.836` | Rear NE Cross-Gable Wing outer north corner |
| `V03` | `14.754` | `14.916` | Rear NE Cross-Gable Wing outer south corner |
| `V04` | `11.329` | `14.522` | Rear Center Recessed Bay north corner |
| `V05` | `11.377` | `7.027` | Rear Center Recessed Bay south corner |
| `V06` | `14.364` | `7.020` | Rear SE Cross-Gable Wing outer north corner |
| `V07` | `14.389` | `1.883` | Rear SE Cross-Gable Wing outer south corner |
| `V08` | `9.293` | `1.774` | SSW rear step-in |
| `V09` | `9.037` | `0.733` | SSW south wall bend |

---

## 4. Architectural & Material Specifications
### Exterior Elevations & Signature Details
- **Palette:** Warm cream sand-finish stucco (`#E5D9C7` main Tudor walls), warm cream painted horizontal clapboard/block (`#E2D7C6` North addition), rich dark chocolate-reddish-brown Tudor timbers, window sashes, bargeboards & scrolled brackets (`#4A251B`), multi-tone dark brown/burgundy running-bond brick (`#532E24` foundation band, alternating window quoins, soldier headers, rowlock sills, front terrace wall, corbeled chimney), weathered buff Indiana limestone (`#C6BEB0` terrace coping, 6 turned classical stone balusters, parapet cap), dark chocolate-brown architectural roof shingles (`#422E27`), bright white TPO/EPDM flat roof membrane (`#DEDCD7`), bright red painted porch bench (`#B52C24`).
- **Front WNW Facade (`v = 0.0..29.55`):**
  - `v = 0.0..7.8`: Recessed Tudor stucco bay (`u = 1.05`) with 6-panel half-timbered frieze under hipped shingle eave, quoined paired multi-pane wood casement window, twin eave spotlights, **bright-red wooden porch bench** behind the **raised dark-brick front terrace wall** (`u = -0.15`, limestone coping + **right 3-baluster limestone opening**).
  - `v = 7.8..11.4`: **Recessed Covered Front Entry Porch** under low-slope brown shingle canopy on heavy scrolled dark-brown timber brackets; arched stucco recess framing the **arched-top dark-stained vertical-plank wood front door** (brass kickplate, vertical peek glass, silver lever handle), narrow brick-quoined vertical sidelight slit left, black keypad + bronze historic plaque right, and **left 3-baluster limestone terrace opening** directly in front of entry.
  - `v = 11.4..17.6`: **Projecting Steep Front Gable Wing** (`u = 0.00`, projecting `1.05 m` ahead of flanking bays): dark-brick foundation band, **4-unit multi-pane dark-wood casement window bank** with deep alternating dark-brick quoins & rowlock sill, **iconic arched `"MARWOOD"` serif lettering over curved brown underline bar**, projecting **corbeled dark-brown timber window-box shelf** on 3 curved brackets, **2F attic paired wood casement window** with brick quoins, **3-panel half-timbered gable peak** with king-post bracket & 3 pairs of stepped exposed rafter corbels along raking bargeboards, return window + downspout on south cheek wall, and **brushed-aluminum flagpole (`Z = 8.8 m`) flying a gently rippled U.S. flag** + stone planter urn!
  - `v = 17.6..20.7`: Left recessed transition bay (`u = 0.85`) with 3-panel half-timbered frieze, high quoined paired casement window, electrical utility meter/conduit pipes, and **campus steel bike rack with parked bicycles** on the gravel/concrete apron.
  - `v = 20.7..29.55`: **North 1-Story Flat-Roof Addition** (`u = 0.65`, `Z_roof = 4.00 m`, `Z_parapet = 4.32 m`) with horizontal cream siding/block, dark-brick basement band + basement casement window, dark-brown horizontal belt beam, quoined 1F paired wood casement window, and concrete parking pad with **two dark-timber railroad-tie wheel stops**.
- **Roof System & Heights:**
  - `Z = 0.00 m`: Campus grade / lawn / parking apron.
  - `Z = 0.90 m`: Main Floor (1F) finished floor slab & raised front terrace top.
  - `Z = 3.85 m`: 1F ceiling underside (`2.95 m` clear height).
  - `Z = 4.00 m`: Main pitched roof eaves (`u = 0.0..15.1`) & North addition white flat roof deck (`Z_parapet = 4.32 m`).
  - `Z = 4.05 m`: Upper Floor (2F Attic Suites) finished floor slab inside main pitched roof envelope.
  - `Z = 7.55 m`: Front projecting steep gable ridge apex (`v = 14.5`).
  - `Z = 7.90 m`: Main SSW–NNE hipped roof ridge (`u = 5.75`, hipping smoothly down to `v = 0.0` at the SSW end and sloping neatly behind the North flat roof parapet at `v = 20.7`).
  - `Z = 9.15 m`: Corbeled dark-brick chimney crown & flue cap at `(u = 6.0, v = 8.4)` (aligned directly over the interior Living Room hearth!).
- **East/Rear & Side Elevations (Contextually Consistent with Aerial & Tudor Revival Vocabulary):**
  - Rear NE (`V01–V02–V03–V04`) and SE (`V05–V06–V07`) projecting cross-gable wings feature matching half-timbered gable peaks, quoined dark-wood casement windows, dark-brick foundation bands, and dark-brown fascia/gutters.
  - Recessed center rear bay (`V04–V05`) features a covered timber rear egress porch/deck with steps, railings, exterior brass sconce, and frosted privacy bathroom window (`MRW_Glass_Frosted`).
  - South hipped end (`V10–V09–V08–V07`) features paired quoined casement windows, half-timbered frieze, and brick foundation band.
  - North flat-roof addition features high kitchen/dining quoined casement windows, service door, rooftop commercial kitchen exhaust mushroom fan + HVAC condenser unit.

---

## 5. Complete Walkable Interior Program (1F Main + 2F Attic Suites)
Because interior as-built floorplans are not publicly published, the interior is designed as a realistic, fully walkable, richly furnished 26-member Purdue men's cooperative house cleanly aligned to every exterior window, doorway, chimney shaft, and roof slope:
- **Level 1 (`Z = 0.90 m`, `2.95 m` clear ceiling):**
  1. **Entry Foyer & Oak Stair Hall (`u = 1.05..6.0, v = 7.4..11.4`):** Arched wood front door opening onto oak plank floor, Tudor wainscot trim, coat bench & cubbies, framed Marwood 1936 crest plaque, and a **closed-riser solid-oak staircase** rising to 2F.
  2. **Formal Tudor Living Room (`u = 0.0..6.2, v = 11.4..17.6`):** Directly behind the iconic 4-unit front gable window; textured running-bond brick fireplace (aligned under exterior chimney!), wrought-iron spark screen, oak mantel with brass clock & Purdue intramural trophies, plush closed-back sofas, oak coffee table, woven rug, open bookcase, framed `MARWOOD COOPERATIVE / EST. 1936` banner.
  3. **South Brotherhood Rec & Study Lounge (`u = 1.05..11.35, v = 0.8..7.4`):** Regulation green-felt **billiards/pool table** with rails & cues, wall-mounted Smart TV (Purdue sports graphic), lounge sectional, plus quiet **Academic Study Alcove** along the south/east windows with student desks, dual-monitor CAD workstation, ergonomic chairs, and Purdue engineering whiteboard.
  4. **Grand Co-op Dining Hall (`u = 0.65..7.5, v = 20.7..29.4`, North Addition West):** Two long solid-oak communal tables seating 16+ brothers with curved-back chairs, table runners, ceramic dinnerware & pitchers, articulated oak buffet credenza, framed **Marwood Class Composite Boards** & brotherhood flag/crest art.
  5. **Commercial Co-op Kitchen & Pantry (`u = 7.5..13.2, v = 20.7..29.4`, North Addition East):** Stainless 6-burner commercial gas range + overhead stainless exhaust hood, backsplash utensil rail, twin-door commercial refrigerator, seamless L-shaped prep counters with double sink, central stainless prep island with crock & bowls, dry-goods pantry shelves, and **Weekly Marwood Kitchen & Duty Roster**.
  6. **1F Brotherhood Bedrooms 101 (NE Wing `u = 7.8..14.7, v = 14.9..20.6`) & 102 (SE Wing `u = 7.8..14.3, v = 2.0..6.9`):** Twin & bunk beds with slatted headboards & ladders, 4-drawer dressers, student study desks with monitors/keyboards/lamps, rugs, framed art.
  7. **1F Communal Men's Bathroom (`u = 6.2..11.3, v = 10.6..14.6`):** Frosted privacy exterior window (`MRW_Glass_Frosted`), seamless 3-sink quartz vanity with mirrors & soap dispensers, 2 privacy toilet stalls, tiled walk-in shower, wall paper-towel dispenser & steel waste bin.
  8. **East Rear Mudroom & Laundry (`u = 6.2..11.3, v = 7.4..10.6`):** Direct walkable rear egress door to East deck & lawn, stacked washer/dryer alcove, utility counter.
- **Level 2 (`Z = 4.05 m`, Attic Suites under Sealed Pitched Roof `Z_ridge = 7.90 m`):**
  1. **2F Upper Landing & Oak Stairwell Balustrade (`u = 4.0..7.2, v = 7.6..14.6`):** Safe enclosed oak railing around stair opening, wide hallway connecting all upper suites.
  2. **2F Front Gable Suite 201 (`u = 0.2..5.6, v = 11.9..17.1`):** Directly behind the iconic 2F `"MARWOOD"` gable attic window; twin beds with headboards, 4-drawer dressers, window study desk overlooking Littleton St, area rug & framed Purdue art.
  3. **2F Rear NE Gable Suite 202 (`u = 6.8..13.4, v = 15.1..20.1`):** Double brotherhood suite inside the NE cross-gable with bunk bed + ladder, desk, dresser & rug.
  4. **2F South Attic Dorm & Quiet Study 203 (`u = 3.2..8.4, v = 4.4..7.6`):** Knee-wall attic dorm with twin beds, study desk & open shelving tucked cleanly beneath the sealed hipped ceiling.
  5. **2F Upper Washroom (`u = 7.2..10.6, v = 10.6..14.6`):** Compact upstairs vanity, mirror, toilet & frosted attic window.
