# Second-Pass Research Dossier — R230 Village Bottle Shoppe (`massing_village_bottle_shoppe_6a17e23`)

## 1. Building Identity & Campus Contract
- **Official Name:** Village Bottle Shoppe #4 (Northwestern Ave Branch)
- **Address:** 1832 Northwestern Avenue, West Lafayette, IN 47906 (SE corner of Northwestern Ave & Lindberg Rd, directly North of Family Express #33 at 1812 Northwestern Ave and across Northwestern Ave from Zundo Family Dentistry at 1827 Northwestern Ave)
- **Parcel / GIS:** Tippecanoe County Parcel `79-07-18-108-001.000-026` (`dlgf_prop_class_code=429`), Indiana Statewide 2018 LiDAR Footprint `objectid=409442`, OSM `way/450618588`
- **Preserved Blender Asset Contract:**
  - File: `modular/buildings/massing_village_bottle_shoppe_6a17e23.blend`
  - Scene: `Building_massing_village_bottle_shoppe_6a17e23`
  - Sole Collection: `Asset_massing_village_bottle_shoppe_6a17e23`
  - Identity Root: `AssetRoot_massing_village_bottle_shoppe_6a17e23` at `(0, 0, 0)` (campus world space)
  - Exact 4-corner GIS footprint (`26.8922 m × 17.5858 m = 472.92 m²`, rotated `+29.96°` CCW from East):
    - `V2` (South corner, `u=0, v=0`): `(-618.6961, 2011.7086)`
    - `V1` (East corner, `u=26.8922, v=0`): `(-595.3973, 2025.1384)`
    - `V0` (North/NE corner, `u=26.8922, v=17.5858`): `(-604.1760, 2040.3763)`
    - `V3` (West/SW corner, `u=0, v=17.5858`): `(-627.4747, 2026.9465)`
    - Centroid: `(-611.4360, 2026.0424)`

## 2. Photogrammetric Architectural Synthesis (All 4 Elevations + Roof)
Cross-referencing the 7.6 cm Indiana GIO aerial (`S08`), Bing leaf-on summer aerial (`S04`), and both exact-branch street-level photographs (`P01` & `P02` in `audit/village_bottle_shoppe/sources/`) completely resolves the facade bearing, roof geometry, and main entrance omitted in first pass:

- **Roof Form (`S02`, `S04`, `S08`, `P02`):** Full **4-slope weathered dark charcoal-brown asphalt-shingle hip roof** (`~4.5:12` pitch, `Z_eave = 4.15 m`, `Z_ridge ≈ 7.65 m`, `0.62 m` boxed white aluminum overhang soffits & K-style gutters with corner downspouts) intersected on the NW front slope by a **white-trimmed triangular front entry cross-gable pediment** spanning `u ≈ 13.0..18.4 m` (centered over the main entrance at `u = 15.7 m`, `Z_peak ≈ 5.35 m`) plus 2 compact dark-metal rear roof vent stacks on the SE slope.
- **NW Main Parking-Lot Storefront (`v = 17.59 m`, `u = 0..26.89 m`, `P01`, `P02`, `S08`):**
  - `u = 0.00..7.60 m` (SW wing nearest Northwestern Ave): Solid dark red-brown running-bond brick wall (`Z = 0.00..3.65 m`) + white stucco frieze band (`Z = 3.65..4.15 m`) + iconic raised **3D red Title Case channel-letter sign `"Village Bottle Shoppe"`** (`u = 0.50..7.35 m`, `Z = 3.12..3.94 m`).
  - `u = 7.60..11.80 m` (Center-West display bay directly behind the blue ADA parking stall in `S08`): Tan split-face architectural CMU block wainscot (`Z = 0.00..1.20 m`) + blue/white ADA `"PARKING"` wall plaque + dark red-brown vertical soldier-course brick sill (`Z = 1.20..1.38 m`) + 3-bay dark-bronze anodized aluminum storefront display windows (`Z = 1.38..3.52 m`) with horizontal upper transom rail (`Z = 2.78 m`), clear glazing, and glowing interior neon beer signs (`"Shiner"`, `"BUD LIGHT"`, `"Yuengling"`).
  - `u = 11.80..14.30 m`: Solid dark red-brown running-bond brick pier (`~11–12` brick courses wide, matching `P02` right of the entry doors).
  - `u = 14.30..17.30 m` (Under the white triangular cross-gable pediment): Dark-bronze commercial aluminum double glass entry doors + flanking sidelite (`Z = 0.14..2.75 m`) with horizontal stainless push/pull bars, red `"OPEN"` & `"WE CARD / 21+"` signs, white hours transom decal, and centered dark-gray LED wall-pack light in the white gable triangle (`P02`).
  - `u = 17.30..26.89 m` (NE wing enclosing the walk-in Beer Cave): Solid dark red-brown running-bond brick with white stucco frieze, deep white overhang, and compact wall-pack security sconce.
  - Continuous brushed concrete front sidewalk (`1.60 m` wide) with ADA entry ramp and concrete wheel stops.
- **SW Side Elevation (`u = 0.0`, facing Northwestern Ave, `S04`, `S08`):** Solid red-brown brick + white frieze & boxed eaves; concrete mechanical pad with **3 commercial HVAC condenser units** (`v = 2.2..7.6 m`) screened by a curved dark mulch bed with lush evergreen shrubs.
- **SE Rear Elevation (`v = 0.0`, facing Family Express #33, `S04`, `S08`):** Solid red-brown brick + white frieze & boxed eaves + continuous row of **15 trimmed upright evergreen arborvitae shrubs** in a foundation mulch bed.
- **NE Side Elevation (`u = 26.89`, facing delivery apron, `S08`):** Solid red-brown brick + concrete delivery apron + dark-bronze steel commercial receiving double service door (`v = 4.6..6.6 m`) flanked by yellow steel protective pipe bollards and an overhead LED wall-pack security light.

## 3. Excluded Non-Subject Sources
- Per `audit/village_bottle_shoppe/README.md`, Tippecanoe County's 2023 Hi ViNE appraisal (`302 Vine St`) documents a completely separate branch and is deliberately excluded.
