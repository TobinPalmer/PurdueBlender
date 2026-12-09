# Second-Pass Research Dossier: Clayton W. Dement Fire Station (Purdue Fire Department, `DMNT`)

- **Manifest Asset ID:** `massing_purdue_fire_department_520430b`
- **Rank:** 173 (Tobin priority cohort)
- **Official Name:** Clayton W. Dement Fire Station — Purdue University Fire Department (PUFD)
- **Building Code:** `DMNT` (Purdue GIS `FID = 211`)
- **Street Address:** 1250 W. Third Street, West Lafayette, IN 47907 (North side of W. Third Street, immediately West of the France A. Córdova Recreational Sports Center / CoRec and East of the Turf Recreation Exercise Center / TREC)
- **Construction / Renovation History:** Original Mid-Century Modern 1-story station occupied **1964** (`OCCUPIED = 1964`); East/North expansion & modernization completed **1985** (`BUILT = 1985`). Named in honor of long-time Purdue Fire Chief Clayton W. Dement. Operates 24/7/365 providing fire suppression, ALS ambulance/EMS (`Medic 11`), hazardous-materials response, technical rescue, and campus fire-prevention/CPR training.
- **Coordinate & Manifest Contract (`kind = detailed`, LOCAL coordinates):**
  - **Blend Path:** `modular/buildings/massing_purdue_fire_department_520430b.blend`
  - **Scene Name:** `Building_massing_purdue_fire_department_520430b`
  - **Collection Name:** `Asset_massing_purdue_fire_department_520430b`
  - **Root Empty:** `AssetRoot_massing_purdue_fire_department_520430b` at `(0.0, 0.0, 0.0)`, rotation `(0.0, 0.0, 0.0)`, scale `(1.0, 1.0, 1.0)` — all building meshes and invisible Cycles interior area lights parented to this Empty.
  - **Master Placement Origin (`placement_origin_xy_m`):** `[-873.2543640136719, 35.95798206329346]` (campus world frame `lat0 = 40.4274, lon0 = -86.9137`).
  - **Legacy Baseline `.blend` SHA-256:** `6a20209ae3db99c028a16d7df11e42a87577b8bee29afc5e0ead98a779b03817` (`146,978` bytes, 100 objects, legacy independent grade `8.4/10` with noted height/bay uncertainty).

---

## 1. Critical Ground-Truth Correction vs. Legacy First-Pass Model

The legacy first-pass `.blend` (`8.4/10`) constructed an invented **`14.60 m`-tall corrugated charcoal-metal "high apparatus hall"** rising above the fire station (`DMNT | high apparatus hall | corrugated upper cladding`). Primary multi-source verification proves this was a perspective misattribution:

1. **April 2026 Google Street View (`sv_01`–`sv_08`):** Shows unmistakably that the tall ribbed charcoal-metal wall visible behind and to the right of DMNT from Third Street belongs to the neighboring **France A. Córdova Recreational Sports Center (CoRec)** across the East service drive — NOT Clayton W. Dement Fire Station.
2. **2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`):** Direct pixel sampling across the exact Purdue GIS FID 211 footprint measures a maximum roof elevation of **`4.80 m` (p90)** / **`4.75 m` (median)** over the central 3-bay apparatus hall, **`3.86–3.95 m`** over the East-North living/training wing, **`3.66–3.75 m`** over the West workshop/support wing, and **`3.16–3.29 m`** over the East-South admin/watch wing. There is **no 14.6 m upper volume anywhere on the parcel**.
3. **Purdue GIS FID 211 Attribute Table (`dmnt_gis_fid211.geojson`):** Records `R = 15.5 ft` (**`4.724 m`**), matching the 3DEP LiDAR median (`4.75 m`) to within `2.6 cm`!
4. **Esri World Imagery z19 Leaf-Off Aerial (`esri_z19_dmnt_gis_overlay.png`):** Confirms a crisp 1-story flat-roofed footprint whose 14 GIS vertices align cleanly with the light-gray standing-seam apparatus hall roof and lower red-fascia side wings.

---

## 2. Exact GIS FID 211 14-Vertex Local Footprint & Orientation

All 14 polygon edges align orthogonally to principal axis **`θ = -1.20°`** (South-facing front elevation faces `-1.20°` from true South; West-to-East axis vector `û = (+0.999781, -0.020942)`, South-to-North axis vector `v̂ = (+0.020942, +0.999781)`).

| Vertex | Local `X` (m) | Local `Y` (m) | Edge Length (m) | Architectural Edge Description |
|---|---:|---:|---:|---|
| `v00` | `-10.0270` | `-11.3420` | `5.993` | West Wing South facade (`v00 -> v01`) |
| `v01` | `-16.0190` | `-11.2154` | `13.085` | West Wing West facade (`v01 -> v02`) |
| `v02` | `-15.7457` | `+1.8663` | `4.787` | West Wing North facade (`v02 -> v03`) |
| `v03` | `-10.9600` | `+1.7662` | `7.640` | Apparatus Hall West rear wall (`v03 -> v04`) |
| `v04` | `-10.8000` | `+9.4042` | `15.670` | Apparatus Hall North drive-through facade (`v04 -> v05`) |
| `v05` | `+4.8670` | `+9.0773` | `7.807` | East-North Living Wing West facade (`v05 -> v06`) |
| `v06` | `+5.0303` | `+16.8830` | `10.006` | East-North Living Wing North facade (`v06 -> v07`) |
| `v07` | `+15.0343` | `+16.6729` | `23.203` | East Living/Dayroom/Patio East facade (`v07 -> v08`) |
| `v08` | `+14.5507` | `-6.5248` | `1.469` | SE Admin Bump-out North return (`v08 -> v09`) |
| `v09` | `+16.0190` | `-6.5579` | `9.530` | SE Admin Bump-out East facade (`v09 -> v10`) |
| `v10` | `+15.8221` | `-16.0857` | `13.211` | East-South Admin/Plaque/Entry South facade (`v10 -> v11`) |
| `v11` | `+2.6135` | `-15.8088` | `3.232` | Admin Wing projecting West return (`v11 -> v12`) |
| `v12` | `+2.6833` | `-12.5781` | `12.733` | 3-Bay Apparatus Hall South facade (`v12 -> v13`) |
| `v13` | `-10.0470` | `-12.3113` | `0.969` | Step-back return to West Wing (`v13 -> v00`) |

- **Exact Local Building Envelope:** `X ∈ [-16.019, +16.019]` (`32.038 m`), `Y ∈ [-16.086, +16.883]` (`32.969 m`), with site driveway apron, flagpole, fire hydrant, and perimeter foundation hedges extending cleanly within a compact site pad around the GIS footprint.

---

## 3. Surveyed 2018 Indiana 3DEP LiDAR NDHM Elevation Schedule

Source: `in2018_29951885_12_ndhm.tif` (EPSG:2966 Indiana State Plane West ftUS, 5-ft grid) -> `ndhm_heights_dmnt_2018.json`.

| Zone | Footprint Span | LiDAR Samples | Median (m) | p90 (m) | Second-Pass Design Roof / Fascia Top (m) |
|---|---|---:|---:|---:|---:|
| **Center 3-Bay Drive-Through Apparatus Hall** | `v13–v12–v05–v04` (`12.73–15.67 m W × 21.72 m N–S`) | 105 | `4.75` | `4.80` | **`4.80 m`** (exposed concrete roof-beam tails + overhanging crimson-red fascia; light-gray standing-seam N–S metal deck) |
| **East-North Living Quarters / Bunk Wing** | `v05–v06–v07` (`10.01 m W × 7.81 m N`) | 37 | `3.86` | `3.95` | **`3.90 m`** (red brick walls + overhanging crimson-red flat fascia; rooftop HVAC & exhaust curbs) |
| **West 1-Story Support / Workshop Wing** | `v00–v01–v02–v03` (`5.99 m W × 13.09 m N–S`) | 30 | `3.66` | `3.75` | **`3.70 m`** (red brick walls + overhanging crimson-red flat fascia; square rooftop exhaust vent) |
| **East-South Admin / Watch / Dayroom Wing** | `v12–v11–v10–v09–v08` (`13.21 m W × 9.53–23.20 m`) | 94 | `3.16` | `3.29` | **`3.30 m`** (red brick walls + deep stepped crimson-red overhanging fascia; recessed dark soffit) |
| **South Apparatus Apron & North Lot** | Exterior grade | 40 | `0.00` | `0.03` | **`0.00 m`** (concrete apron with painted yellow/white bay lane markings) |

---

## 4. Facade-by-Facade Architectural & Material Inventory (Verified from `sv_01`–`sv_08` & Aerial)

### 4.1 Primary Architectural Palette
- **Masonry:** Warm Mid-Century Purdue running-bond red-brown variegated brick (`#6E3529`–`#8A4435`) with recessed light-gray mortar joints and matching soldier-course/brick piers.
- **Signature Overhanging Flat Fascia:** Deep crimson-red painted architectural metal fascia (`#8E2424`–`#9B2A28`) with crisp stepped drip-edge shadow reveal and dark-gray/charcoal underside soffits wrapping all 4 roof tiers.
- **Precast Concrete Structure:** Raw light-buff/gray architectural concrete lintel beam across the 3 apparatus bays (`Z ≈ 3.85..4.35 m`) and **regular rows of projecting white/light-concrete roof-beam tails (rafter pockets)** visible along BOTH the West (`sv_06`) and East (`sv_08`) upper eaves of the `4.80 m` Apparatus Hall immediately beneath its crimson-red fascia.
- **Roof Membranes:** Light-gray N–S standing-seam metal roof deck on the central Apparatus Hall; medium-gray built-up/EPDM flat roof membranes with aluminum perimeter gravel-stop flashing on the East and West wings (`esri_z19_dmnt_clean.png`).

### 4.2 South Facade (Primary Elevation — W. Third Street, `sv_01`, `sv_04`, `sv_05`, `sv_06`)
- **West Wing (`v01..v00`, `5.99 m`, `Z = 3.70 m`):**
  - Flush white/off-white painted steel utility/exit door on the right adjacent to Bay 1 (`0.95 m W × 2.15 m H`).
  - Two small dark-bronze-framed square windows (`0.85 m W × 0.90 m H`) with thin concrete sills centered/left on the brick face.
  - Lush dark-burgundy barberry shrubs directly under the windows, transitioning to a dense dark-green evergreen hedge wrapping the SW corner.
  - Classic **bright yellow Purdue fire hydrant** on the front grass lawn immediately West of the concrete apparatus apron (`sv_01`, `sv_02`, `sv_06`).
- **Central 3-Bay Apparatus Hall (`v13..v12`, `12.73 m`, `Z = 4.80 m`):**
  - **3 identical tall white horizontal-ribbed sectional overhead bay doors** (`~3.45 m W × 3.70 m H` each) separated by narrow crimson-red painted vertical piers (`~0.35 m W`), recessed under the concrete lintel beam and overhanging crimson-red fascia (`Z = 4.35..4.80 m`).
  - **Vision Lites:** Each bay door contains **1 horizontal row of 4 dark rectangular glass vision lites** at `Z ≈ 1.15–1.55 m` (2nd panel from bottom), constructed as transparent single-sheet outward-normal glazing (`0` blocked glazing) so the real apparatus inside is visible from outside!
  - **Exterior Lighting:** Compact dark-bronze wall-pack floodlights centered above the bay headers.
  - **Concrete Apparatus Apron:** Sloped concrete driveway apron with painted **yellow outer bay lane stripes** (left & right of Bay 1, right of Bay 3) and a **white center lane stripe** between Bays 2 & 3 (`sv_01`, `sv_04`).
- **East-South Admin / Watch / Lobby Wing (`v12..v11..v10`, projects `3.23 m` South, `13.21 m` wide, `Z = 3.30 m`):**
  - **Recessed Main Personnel Entry:** Tucked into the inside SW corner right next to Bay 3 (`sv_04`, `sv_05`): dark-bronze aluminum full-glass entry door with horizontal push bar, aluminum kickplate, intercom/keypad on the left jamb, and recessed soffit downlight.
  - **SW Recessed Watch Bay:** Tall vertical dark-bronze picture window (`~1.05 m W × 1.95 m H`) immediately right of the entry door with visible light-cream interior blinds, low brick planter bench (`~0.42 m H`) with limestone coping cap along the base, and a small recessed dark-framed square louver/AC unit to its right (`sv_05`).
  - **Protruding Center Plaque Bay (`~4.0 m W`):** Features the iconic square limestone/buff-stone **Purdue Fire Department Station Plaque** (`~1.15 m W × 1.00 m H` in dark bronze trim) reading `"PURDUE"` (top), `"FIRE DEPARTMENT"` (bottom), with central red-and-gold Maltese Cross Fire Department crest flanked by two circular Purdue/Indiana emblems (`sv_05`).
  - **Recessed SE Corner Bay:** High horizontal dark-framed clerestory window tucked directly under the deep crimson fascia soffit, fronted along the SE lawn by a continuous trimmed dark-green evergreen boxwood/yew hedge (`sv_01`, `sv_03`, `sv_05`).
  - **Flagpole:** Tall brushed-silver aluminum flagpole standing on the grass lawn just outside the SW corner of the East wing, flying the **United States Flag** (and small red/white pennant below it, `sv_05`, `sv_08`).

### 4.3 East Facade (`v10..v09..v08..v07`, `32.7 m` total N–S, `sv_03`, `sv_08`, `esri_z19`)
- South bump-out (`v10..v09`, `9.53 m`, `Z = 3.30 m`): Side personnel door near the SE corner (`0.95 × 2.15 m`) + horizontal admin window, continuous overhanging crimson-red fascia.
- Recessed patio & service notch (`v09..v08..v07`): Low weathered vertical-board cedar/gray **wood privacy fence** (`~1.20 m H`) enclosing a crew side patio and HVAC condenser yard; dark-green crew side-door awning; regular row of **5 horizontal living-quarters / dayroom / training windows** and steel service doors running north to the `3.90 m` East-North wing (`v07`), topped by continuous crimson-red fascia.
- **Upper Apparatus Hall Clerestory Wall (`Z = 3.30..4.80 m`):** Clearly visible rising behind the East wing roof in `sv_08`, showcasing the regular row of **exposed white/light-concrete projecting roof-beam tails** beneath the `4.80 m` crimson-red overhanging fascia!

### 4.4 West Facade (`v01..v02..v03..v04`, `sv_02`, `sv_06`, `sv_07`, `esri_z19`)
- West Wing (`v01..v02`, `13.09 m`, `Z = 3.70 m`): Clean Purdue red-brick wall with overhanging crimson-red fascia, 2 small high utility/workshop windows, exterior wall conduit/hose bib, and dense evergreen foundation hedge wrapping the SW corner.
- Upper Apparatus Hall West wall (`v03..v04` & `Z = 3.70..4.80 m` above West wing): Exposed white/light-concrete projecting roof-beam tails under the `4.80 m` crimson-red fascia (`sv_06`, `sv_07`).

### 4.5 North Rear Facade (`v02..v03..v04..v05..v06..v07`, `esri_z19`)
- **Drive-Through Rear Apparatus Doors (`v04..v05`, `15.67 m`):** 3 matching white sectional overhead bay doors opening directly onto the North rear concrete service apron (allowing straight pull-through bay staging for Engine 11, Truck 11, and Medic 11!), plus a rear steel service exit door and exterior wall-pack lights.
- **East-North Living Wing North Face (`v06..v07`, `10.01 m`, `Z = 3.90 m`):** Red brick wall with overhanging crimson-red fascia, 3 crew bunkroom/fitness windows with concrete sills, and rooftop HVAC unit + kitchen hood exhaust fan.

---

## 5. Walkable Interior Programmatic Layout (Grounded in PUFD Station Operations & `pufd_engine11_ladder_bay_2013.jpg`)

Every interior room fits cleanly inside the exact 14-vertex GIS shell with proper wall thickness, ceilings, lighting, glazing continuity, and zero geometric overlap:

1. **Central 3-Bay Drive-Through Apparatus Hall (`12.7–15.6 m W × 21.7 m N–S`, `Z = 0.0..4.55 m`):**
   - Sealed light-gray epoxy floor with painted yellow bay lane stripes and central recessed cast-iron floor trench drains.
   - Exposed painted steel open-web roof joists, overhead yellow/black Plymovent diesel exhaust extraction tracks & flexible hoses, industrial high-bay LED fixtures.
   - **Three Sculpted Authentic Purdue Fire Department Apparatus (matching `pufd_engine11_ladder_bay_2013.jpg`):**
     - **Bay 1 (West): `ENGINE 11` (Unit 256)** — Red/black-top American LaFrance custom pumper with chrome slatted grille, gold `"ENGINE 11"` / `"256"` nose & door decals, extended diamond-plate front bumper w/ chrome bell & federal siren, red/white emergency lightbar, midship pump control panel w/ pressure gauges & brass intakes, roll-up silver equipment doors, rear hose bed w/ folded yellow/red supply hoses, 6 rubber tires & chrome rims.
     - **Bay 2 (Center): `TRUCK 11` (`PURDUE FIRE` Aerial Ladder)** — Authentic white-over-red custom cab with gold reflective stripe & `"PURDUE FIRE"` door emblem, stabilizer outriggers, turntable pedestal, and full 3D white steel lattice aerial ladder boom.
     - **Bay 3 (East): `MEDIC 11` (Purdue Fire ALS Ambulance)** — Crisp white Type I modular box ambulance with crimson & Purdue-gold striping, `"PURDUE FIRE EMS | MEDIC 11"` graphics, rear red/white reflective chevron panels, roof lightbar, and interior stretcher bay.
   - **West Bay Turnout Gear Wall:** Red open-wire firefighter turnout lockers stocked with tan/black reflective turnout coats, yellow & red fire helmets, black bunker boots, yellow SCBA air cylinders, and red fire-hose storage rack.
2. **West Wing — Turnout Decon, SCBA Compressor & Workshop (`5.99 m × 13.09 m`, `Z = 0.0..3.30 m`):**
   - Commercial stainless turnout-gear extractor washer & drying cabinet, breathing-air cascade compressor & SCBA fill station, red rolling tool cabinet, heavy steel workbench, utility sink, and South exit door.
3. **SE Front Lobby & PUFD Heritage Display (`v12–v11–v10` SW corner):**
   - Recessed glass entry vestibule, terrazzo floor, framed **Purdue Fire Department 1963–Present Heritage Plaque & Maltese Cross Crest**, glass trophy & historic brass fire-helmet display case, visitor bench, and glazed pass-through into the Watch Office.
4. **Watch / Dispatch Office & Chief's Admin Suite (East-South Wing):**
   - Corner watch window overlooking the front apron & Third Street, wrap-around dispatch console with 3 lit **Tippecanoe 911 / PUFD CAD Dispatch Monitors** (packed RGBA screens), radio handsets, wall-mounted **Purdue Campus Fire Alarm & Hydrant Response Map**, and Fire Chief walnut desk with curved ergonomic chairs.
5. **Firefighter Dayroom & Commercial Station Kitchen (East Mid Wing):**
   - 4 beveled navy/crimson plush recliners facing a wall-mounted flat-screen TV & live **Station Alert / Shift Status Board** (`SHIFT A / B / C`), long solid-oak firehouse dining table with 8 sculpted curved chairs, and full articulated firehouse kitchen (shaker cabinets w/ toe-kicks & chrome pulls, granite island, commercial stainless 6-burner gas range & exhaust hood, double-door stainless refrigerator, recessed sink, coffee maker).
6. **Training / Community CPR & Stop-the-Bleed Classroom (East Mid-North):**
   - Training tables & ergonomic chairs, CPR/AED manikin trainer kit, dry-erase whiteboard with fire-ground ICS tactics diagrams and `"PURDUE FIRE — CPR / STOP THE BLEED"` training display.
7. **Crew Bunkroom / Sleeping Quarters (East-North Wing, `v05–v06–v07`, `Z = 0.0..3.45 m`):**
   - Semi-private partitioned bunk cubicles with oak bed frames, navy/Purdue-gold bedding, red personal gear lockers, bedside reading lamps, and red night-alert overhead status strip.
8. **Station Fitness Room & Tiled Crew Restroom / Shower Suite (East-North-East):**
   - Rubber gym floor, squat rack & barbell, dumbbell rack, treadmill, wall mirror; adjacent subway-tiled restroom & shower suite with true 3D recessed porcelain sinks, mirror, toilet stall with chrome headrail, and tiled firefighter shower stall.

---

## 6. Primary Source Inventory (`audit/massing_purdue_fire_department_520430b/second_pass/sources/source_index.json`)

All 15 primary source files are stored and SHA-256 indexed in `audit/massing_purdue_fire_department_520430b/second_pass/sources/`:
- `dmnt_gis_fid211.geojson` — Official Purdue Campus GIS FID 211 polygon & attributes (`BLDG_ABBR=DMNT`, `R=15.5 ft`, `OCCUPIED=1964`, `BUILT=1985`).
- `in2018_29951885_12_ndhm.tif` & `ndhm_heights_dmnt_2018.json` — 2018 Indiana 5-ft 3DEP LiDAR Normalized Digital Height Model & 7-zone elevation statistics.
- `esri_z19_dmnt_clean.png` & `esri_z19_dmnt_gis_overlay.png` — Esri World Imagery z19 leaf-off aerial and exact 14-vertex GIS alignment verification.
- `sv_01_south_front_wide.jpg` through `sv_08_far_se_third_st.jpg` & `gsv_shots_meta.json` — 8 rectilinear April 2026 Google Street View captures documenting South, West, SW oblique, SE oblique, East elevation, 3-bay doors, bronze/stone plaque, flagpole, yellow fire hydrant, and exposed concrete roof-beam tails.
- `pufd_engine11_ladder_bay_2013.jpg` — Published Purdue Fire Department interior bay photograph showing `ENGINE 11` (Unit 256) and `PURDUE FIRE` aerial ladder inside Dement Fire Station.
