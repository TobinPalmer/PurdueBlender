# Independent Second-Pass Visual Review — Rank 196 Faith West Community Center (`revision_r01`)

- **Building ID:** `massing_faith_west_community_center_84aa829` (1920 Northwestern Ave, West Lafayette, IN)
- **Asset:** `modular/buildings/massing_faith_west_community_center_84aa829.blend`
- **Verified SHA-256:** `53178ee83f2395e4eb433111b2a88ff79623319037a3611892c07f826beabb00`
- **Reviewer:** `verifier-1` (Gemini, Independent Visual Reviewer #1)
- **Exterior Score:** **7.8 / 10.0**
- **Interior Score:** **5.5 / 10.0**
- **Overall Score:** **6.65 / 10.0**
- **Acceptance Threshold:** **10.0 / 10.0 (BOTH Exterior & Interior)**
- **Decision:** **`accepted: false`** — 9 concrete actionable findings (`R01-F01` through `R01-F09`) identified against primary 4K photography, `faith_west_4br_layout.jpg`, and independent Blender 5.3.1 geometry/SAT/floating audits.

---

## Executive Summary

`revision_r01` establishes a strong OSM Way `743763888` 4-zone macro shell with clean Scene/Collection/Root hierarchy, `0` inverted closed shells across `14,277` closed components, `12/12` packed RGBA textures, and `78/78` invisible native Cycles AREA lights. However, independent BVH SAT & floating audits plus direct side-by-side inspection against the 4K KJG Architecture photos, Titan drone oblique, and Faith West 4BR floorplan uncovered **9 major/critical findings** across both Exterior and Interior that require a substantial `revision_r02` overhaul.

---

## Independent Technical Audit Summary

| Gate / Check | Result | Notes |
|---|---|---|
| Asset opens cleanly & SHA-256 verified | **PASS** | `53178ee8...bb00` (`2,451,685` bytes) |
| Scene / Collection / Root / Clean Export | **PASS** | `Building_...` / `Asset_...` / `AssetRoot_...`, `0` cams/fonts/libs/unpacked images, `78` invisible AREA lights |
| Centroid-Referenced Outward Normals | **PASS** | **`0` inverted** across `14,277` closed manifold shells |
| SAT Coplanar Z-Fighting (4 mm & 6 mm) | **FAIL** | **`21` `diff_mat` + `43` `same_obj_same_mat` same-normal overlaps** (up to `4,277.5 cm²` Fitness roof/brick Z-fighting, `2,390 cm²` SW tower brick overlap, `15` L2–L4 kitchen backsplash/cabinet overlaps) — see `R01-F01` |
| Floating Groups (`>18 mm`) | **FAIL** | `43` groups (`20.0–27.6 mm` floating exterior signs & Fitness HVAC ducts, detached playground mulch/concrete) — see `R01-F01` |
| Exterior Sign Clipping & Photo Fidelity | **FAIL** | Flat grey plaques sliced by curved brick (`r01_ext_03`) & sticking off rotunda (`r01_ext_02`), pale salmon brick & pale grey roof, missing 5 Cafe slot windows & 4th-floor SW recessed balcony — see `R01-F02`–`R01-F04` |
| Interior Partitioning, Wet Rooms & Fixtures | **FAIL** | All 33 L2–L4 apartments unpartitioned with exposed toilets in living/dining space (`int_10`, `r01_int_02`); L1 Restroom toilet exposed in front of clear ground-floor window (`r01_int_01`); missing visible ceiling light fixtures across nearly every room — see `R01-F05`–`R01-F09` |

---

## Actionable Findings (`revision_r02` Fix List)

1. **`R01-F01` (Critical, Both — SAT Z-Fighting & Floating Assemblies):** Eliminate all `21 diff_mat` + `43 same_obj_same_mat` SAT overlaps at 4 mm & 6 mm (trim Fitness curved `Ext_Roof_TPO_White` inset clear of `Ext_Brick_Red` parapet, remove duplicate SW brick tower faces at `uvz=[31.65,6.17]`, separate L2–L4 `Int_Subway_Tile` from `Int_Wood_Walnut` cabinets) and ground/anchor all 43 floating groups (`FW_Sign_*` letters, `Int_Duct_Galv` hangers, playground/patio slabs).
2. **`R01-F02` (Major, Exterior — Curved Signage Clipping & Brick/Roof Color Calibration):** Remove the flat grey rectangular backing plaques on BOTH the East `MAIN ENTRANCE` rotunda (`r01_ext_02`) and curved SW `FITNESS` wall (`r01_ext_03` where brick slices straight through `ITNE`), mounting individual 3D gold letters tangent to the brick curve (`<=5 mm` standoff); recalibrate `Ext_Brick_Red` from washed-out pale salmon-pink to deep dark chocolate-russet red-brown brick and roof shingles from pale silver-grey to deep dark charcoal-slate (`titan_aerial_oblique.jpg`, `kjg_photo_05.jpg`).
3. **`R01-F03` (Major, Exterior — Facade Openings & SW Tower Balcony):** Replace the wide horizontal window on the Cafe south east bay with the real **5 narrow vertical slot windows beneath a projecting concrete eyebrow canopy** (`faith_west_entrance.jpg`); clear the milky frosted haze from curved Fitness storefront glazing (`r01_ext_03` vs `faith_west_campus_ext.jpg`); add the missing **4th-floor recessed balcony** to the SW 4-story red-brick tower (3 stacked recessed balconies on L2, L3, L4 framed by brick piers, `titan_aerial_oblique.jpg`).
4. **`R01-F04` (Moderate, Exterior — Cafe Patio & SW Playground Polish):** Upgrade Cafe umbrellas to vibrant deep orange-and-white stripes and `CA/FE` sculpture to rich vibrant orange on a compact concrete plinth (`faith_west_campus_ext.jpg`); replace the 2-rail ranch fence around the SW Preschool Playground with white vertical-picket vinyl fencing and richer play equipment (`titan_aerial_oblique.jpg`).
5. **`R01-F05` (Critical, Interior — Unpartitioned L2–L4 Apartment Warehouses With Exposed Toilets):** Partition ALL 33 L2–L4 student apartments per `faith_west_4br_layout.jpg` with enclosed private bedrooms (walls, 6-panel doors, closets), enclosed private bathrooms (walls, doors, tubs/showers, toilets, vanities — zero exposed toilets in open living rooms!), defined galley kitchens, living/dining zones with rugs & ceiling fans, continuous exterior-wall baseboards, sealed balcony-recess ceiling soffits (`r01_int_02`), and close/program the unreachable SE stairwell alcove.
6. **`R01-F06` (Critical, Interior — L1 Restroom Toilet Exposed In Front of Clear Exterior Window):** Relocate L1 restroom stalls onto solid interior walls with full front pilasters, hinged stall doors, latches, and grab bars; frost restroom exterior glass; add multi-sink vanity/mirrors, paper towel dispenser, trash bin, and recessed ceiling lights (`r01_int_01_restroom_window_toilet.png`).
7. **`R01-F07` (Major, Interior — Missing Visible Ceiling Light Fixtures Across All 4 Floors):** Add modeled visible 3D light fixtures aligned with invisible AREA lights in Cafe, Lobby/Lounge coffers, Gym (high-bay LEDs), Fitness (suspended linear fixtures), Multipurpose/Preschool/Corridors (2×4 ACT troffers), Restrooms, and all 33 Apartments (ceiling fans w/ light kits), plus corridor room plaques and an interior stairwell view.
8. **`R01-F08` (Major, Interior — Placeholder Furniture & Equipment Props):** Replace legless crate coffee tables (`int_09`/`10`), bare box espresso machine & glowing square cube oven (`int_01`), raised 3D pipe jump circle & missing 3-pt arcs/free-throw circles/hoop net/shooter's square in Gym (`int_02`), raw X-crossing open HVAC cylinders in Fitness (`int_03`), blocky green-stick planters & empty reception counter (`int_04`), and solid block preschool cubbies (`int_07`) with realistic modeled architectural props.
9. **`R01-F09` (Major, Interior — L1 Showcase Photo Fidelity vs 4K KJG Photos):** Upgrade Main Lobby (`r01_int_03` vs `kjg_photo_02/04`) with the curved rotunda ceiling cove/soffit, recessed downlights, and glass-framed `PRESCHOOL` & `FITNESS CHILDCARE` interior storefronts/signage; upgrade Study Lounge / Fireplace Great Room (`r01_int_04` vs `kjg_photo_06/07`) with signature teal accent walls, hanging brass chain-curtain dividers, patterned carpet with orange accent stripes, coffer downlights, and a glass-enclosed linear flame hearth inside a dark mosaic tile fireplace.
