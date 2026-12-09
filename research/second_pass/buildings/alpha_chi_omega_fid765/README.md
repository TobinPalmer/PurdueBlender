# Research Dossier — R202 Alpha Chi Omega (`alpha_chi_omega_fid765`)

## 1. Verified Identity & Geodetic Contract
- **Official Name:** Alpha Chi Omega — Alpha Beta Chapter (Purdue University)
- **Address:** **851 David Ross Road, West Lafayette, IN 47906** (Tower Acres Greek neighborhood, backing onto Purdue Kampen / Ackerman-Allen Golf Course)
- **Purdue GIS:** `FID 765`, `BLDG_ABBR = SOACO`, `BUILDING_1 = 6902`, `OWNER = GREEK`, `Extrution = 33` ft (`10.06 m`)
- **Asset Contract (`modular/manifest.json`):**
  - `id`: `alpha_chi_omega_fid765` (already clean; no `massing_` prefix)
  - `file`: `modular/buildings/alpha_chi_omega_fid765.blend`
  - `scene`: `Building_alpha_chi_omega_fid765`
  - `collection`: `Asset_alpha_chi_omega_fid765`
  - `root`: `AssetRoot_alpha_chi_omega_fid765` at `(0, 0, 0)`
  - **`local_coordinates: true`** — geometry stays in **local coordinates** centered on the GIS centroid (`placement_origin_xy_m = [-1081.086544, +817.239655]`), rotated at exact building principal bearing **`THETA = +46.28°`** (`+u` = SW -> NE along the front, `+v` = SE -> NW toward the rear golf course).
  - Exact 19-vertex GIS polygon (`639.72 m²`) in building-aligned `(u, v)` coordinates:
    - **Central Projecting Front Block:** `u = -10.78 .. +10.93` (`21.71 m`), `v = -11.06 .. +1.34` (`12.40 m` deep, projecting `2.18 m` SE!)
    - **Recessed SW Wing:** `u = -18.53 .. -10.78` (`7.75 m`), `v = -8.89 .. +1.30` (`10.19 m` deep)
    - **Recessed NE Wing:** `u = +10.93 .. +18.70` (`7.77 m`), `v = -8.87 .. +1.34` (`10.21 m` deep), with a `0.85 m × 1.88 m` NE end projection (`u = +18.28..+19.13, v = -5.77..-3.89`)
    - **NW Rear Stem Wing:** `u = -7.13 .. +6.86` (`13.99 m` wide), `v = +1.30 .. +16.57` (`15.27 m` deep)
    - **NE Rear Courtyard Patio Pocket:** `u = +6.86 .. +16.80, v = +1.34 .. +12.50` — sits **100% inside the existing T-footprint bounding box** (`local_bounds_m` preserved within `<= 0.5 m`!).

## 2. Architectural Character & Exact Proportions
Built in **1964–65** and modernized via the **2013 Formal Living/Parlor/Library remodel** and the **2016–2018 $1M Centennial Campaign by KJG Architecture** (West Lafayette):
- **Architectural Style:** **French Second Empire / Collegiate Georgian Revival** — **2 full stories of warm variegated red brick** (`1F: Z=0.35..3.65 m`, `2F: Z=3.65..6.95 m`) crowned by a **tall 3rd-story steep charcoal-slate mansard roof** (`3F: Z=6.95..10.20 m`, matching Purdue GIS `Extrution = 33 ft = 10.06 m`!) with a flat dark-membrane upper deck (`Z = 10.15 m`, verified directly on leaf-off `esri_z20_aerial.png`!).
- **Front SE Portico (`u = -6.60..+6.75`, verified against real post-2017 photo `axo_real_front_crop.png` + KJG rendering `axo_2016_ext_crop.png`):**
  - **1F Ground Arcade:** 3 wide **semicircular cream-limestone arches** on 4 stout cream piers w/ plinth bases & molded capitals, sheltering a deep covered porch (`v = -11.06..-8.85`) with central dark-bronze glass double entry doors (topped by a circular gold Alpha Chi Omega lyre medallion transom), flanking multi-pane arched porch windows, hanging lanterns, and wrought-iron benches.
  - **2F Covered Balcony Loggia:** 4 cream classical square columns framing 3 open balcony bays (center bay crowned by a graceful segmental arch!), black wrought-iron picket balustrade spanning all 3 bays w/ a central gold 3D Alpha Chi Omega lyre crest, and 3 tall dark-framed French balcony doors opening onto the red-brick loggia wall.
  - **3F Classical Triangular Pediment (`u = -2.65..+2.80, Z = 7.18..10.55 m`):** Cream/off-white tympanum framed by crisp molded raking cornices with bold **3D dark-bronze `ΑΧΩ` Greek letters** centered prominently on the pediment (matching the real as-built post-2017 photo `axo_real_front_crop.png`!).
- **Fenestration, Trim, Mansard Dormers & Chimneys:**
  - **Continuous red brick** across 1F & 2F (NO clunky horizontal white belt courses between 1F & 2F!), low pale limestone plinth (`Z = 0.00..0.48 m`), tall dark-charcoal-framed 1-over-1 / 2-over-2 windows w/ cream limestone sills & subtle keystone lintels.
  - **Dark hunter-green / deep bronze molded box cornice & gutters** (`Z = 7.00..7.22 m`) directly beneath the steep charcoal-slate mansard (`~69°` slope).
  - **Tall white-cased segmental-arch French mansard dormers** aligned strictly above every window column (`2` on SW front wing + `1` left-center + pediment + `1` right-center + `2` on NE front wing = **6 front dormers**, plus matching dormers along SW, NE, and NW rear mansard slopes!).
  - **Tall projecting red-brick SW end chimney** rising on the SW front-left corner (`u = -18.53, v = -7.60..-6.15`, `Z = 0.00..12.15 m`) with stepped brick corbel & pale limestone cap, plus compact central flue chimney & low rooftop exhaust vents matching `esri_z20_aerial.png`.
  - **Renovated NE Rear Brick Patio (`u = +7.0..+16.6, v = +1.5..+12.2`):** Enclosed by a low red-brick courtyard garden wall w/ limestone coping, featuring the **monumental stacked-stone outdoor fireplace (`axo_2016_dining_crop.png`)**, brick herringbone pavers, patio tables/chairs, and crimson patio umbrellas!
