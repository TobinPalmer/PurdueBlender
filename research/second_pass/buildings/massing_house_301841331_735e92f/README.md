# Research Dossier — R200 Alpha Phi (`massing_house_301841331_735e92f`)

## 1. Building Identity & Campus Contract
- **Official Name:** Alpha Phi Sorority — Delta Mu Chapter House (`BLDG_ABBR: SOAF`, Purdue Building `#6905`, Purdue GIS `BuildingShapesZip4` `FID 648`)
- **Street Address:** 801 David Ross Rd, West Lafayette, IN 47906 (`40.434269° N, -86.926885° W`)
- **OSM Way:** `301841331`
- **Modular Asset Contract (`modular/manifest.json`):**
  - Asset ID: `massing_house_301841331_735e92f`
  - Scene: `Building_massing_house_301841331_735e92f`
  - Collection: `Asset_massing_house_301841331_735e92f`
  - Root Empty: `AssetRoot_massing_house_301841331_735e92f` (identity transform; all geometry retained in campus world coordinates)
  - Baseline SHA-256: `0e588ffdb41aa611cab94cbd04b336adfe816af8c0fe6962c46a28782c060f03`
  - Baseline World Bounds: `X = [-1138.2283, -1097.7427]`, `Y = [750.2991, 779.2090]`, `Z = [-0.1000, 8.2600]` (`source_bounds_world_m` Z ceiling `16.0 m`).

## 2. Exact Orthogonal Footprint Geometry (UV Coordinate Basis)
The 16-vertex outer wall ring extracted from `House_301841331` is an exact 90° orthogonal L-plan rotated by `-37.2824°` (`+U` = SE along NE/SE wing, `+V` = NE along SW wing, origin at `v01 = (-1138.0775, 757.0302)`):
- **SW Wing (`U ∈ [-0.38, 12.38]`, `V ∈ [0.00, 23.91]`):** Width `12.76 m`, Length `23.91 m`, with recessed SW stair end tower (`U ∈ [0.00, 10.83]`, `V ∈ [0.00, 4.16]`).
- **NE/SE Wing (`U ∈ [4.26, 28.17]`, `V ∈ [18.15, 30.90]`):** Width `12.76 m`, Length `23.91 m`, with recessed SE stair end tower (`U ∈ [24.01, 28.17]`, `V ∈ [18.53, 29.31]`).
- **Exact Footprint Area:** `546.98 m²` per floor (`~2,188 m²` gross across 4 stories).

## 3. Verified Architectural Character & Era
Constructed in the mid-1960s (documented in the Purdue *1966 Debris* at 801 David Ross Rd), Alpha Phi is a classic **Mid-Century Collegiate Modern / New Formalist** 4-story L-shaped sorority chapter house — completely unlike the erroneous 2-story red-brick pitched-roof placeholder massing in the baseline `.blend`:
- **Massing:** Unified **4-story flat-roofed L-plan** (`Z = 0.00..14.12 m` top of parapet coping; 4 full habitable stories: Walkout Level 1, Main Formal Level 2, Residential Levels 3 & 4).
- **Primary Materials:**
  - Warm pale cream / ivory painted architectural CMU block with crisp horizontal running-bond coursing on end stair towers (`v00–v01`, `v09–v10`) and lower walkout base.
  - Smooth pale cream precast limestone/concrete vertical piers, horizontal slab stringcourses, and deep waffle-grid residential window surrounds.
  - Dark anodized bronze/charcoal aluminum window frames, mullions, arched storefront doors, balcony railings, and flat roof coping fascia.
  - Flat dark-charcoal EPDM membrane roof with light metal parapet coping, `4 + 3` curved-top white HVAC condenser bank along the NW junction, central rooftop air-handling unit, and paired white exhaust vents along the parapets.
- **Signature Exterior Elements:**
  1. **NE Terrace Elevation (`v06–v07`, `19.75 m`):** Level-1 5-bay arched-top dark-bronze dining arcade opening onto a paved stone terrace & circular stacked-stone firepit (`v07–v09` corner) with wrought-iron café seating; Level-2 cantilevered concrete balcony deck (`~2.2 m` deep) with dark-bronze vertical picket railing, spherical globe lamps, and recessed floor-to-ceiling sunroom glazing; Levels 3–4 deep waffle-grid recessed bedroom windows (`4 – solid – 4 – solid – 2` along `+U`).
  2. **SE Parking-Lot Elevation (`v09–v10`, `10.78 m`):** Blank horizontally-scored cream masonry end tower with crisp vertical panel reveals, brushed metallic **`Α Φ` / `ALPHA PHI`** Greek signage on the south half, and a projecting flat-roofed **Entry Porte-Cochere / Canopy** (`5.2 m × 4.4 m`, gravel/concrete top, dark-bronze fascia, cream piers) sheltering the brushed-aluminum/glass double main doors. Adjacent `v10–v11` return carries 3 tall vertical stairwell slit windows.
  3. **Inner L-Courtyard Elevations (`v12–v13` & `v13–v14`):** Exterior concrete staircase with black wrought-iron railings rising along `v13–v14` from the courtyard walkway to a recessed covered Level-2 arched loggia/colonnade; 4 large dark-bronze lounge windows on Level 2 of `v12–v13`; upper waffle-grid bedroom windows (`2 – solid – 4 – solid – 2` on `v13–v14`, `4 – solid – 2` on `v12–v13`).
  4. **NW Golf-Course Elevation (`v03–v04`, `19.75 m`):** Walkout Level-1 and Level-2 dark-bronze window walls overlooking the golf fairway, topped by Levels 3–4 deep waffle-grid bedroom bays (`4 – solid – 4 – solid – 2` along `+V`).
  5. **SW End Tower (`v00–v01`, `10.83 m`):** Blank horizontally-scored cream masonry stair tower matching the SE end.

## 4. Verified Interior Aesthetic (`panhellenic_alphaphi_02.jpg`)
- **Grand Floating Oak Staircase:** Thick honey-oak treads on matte-black steel open stringers with matte-black wrought-iron balusters and tiered crystal chandelier in a bright cream/white double-height foyer alcove.
- **Formal Living / Sunroom Parlor (Level 2):** Coffered white architectural ceiling tiles, warm cream/taupe walls, curved-top dark-bronze glazing overlooking the NE terrace, floor-to-ceiling sheer white and charcoal draperies, tiered crystal chandelier, classic cream/bordeaux seating.
- **Chapter / Casual Lounge (Level 1):** Weathered exposed red-brick accent wall paired with modern charcoal tufted sofas and Alpha Phi **Bordeaux (`#7A1B2E`) & Silver** collegiate accents.
- **Complete 4-Level Interior Program:** Full navigable floorplates on Levels 1, 2, 3, and 4 with zero dark/unlit voids, unobstructed circulation linking BOTH end stairwells (`SW` and `SE`) and the central Grand Floating Staircase on every floor, and museum-grade custom Alpha Phi artwork packed 100% inside the `.blend`.
