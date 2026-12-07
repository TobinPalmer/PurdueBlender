# Stanley Coulter Hall (`stanley_coulter_hall`) — Second-Pass Changelog (`r02`)

- **Asset Path:** `modular/buildings/stanley_coulter_hall.blend`
- **Exported Collection:** `Asset_stanley_coulter_hall` (`AssetRoot_stanley_coulter_hall` identity root)
- **Builder Script:** `modular/buildings/build_stanley_coulter_hall_second_pass.py`
- **Review Renderer:** `audit/stanley_coulter_hall/second_pass/render_sc_review.py`
- **Asset SHA-256 (`r02`):** `144ad0e66e0a7eae3df36b4e8fa30e83475c5cbf2ffd92008fe60646c8d419e3`
- **Local Bounds (`r02`):** `X ∈ [-29.2296, 29.3429]`, `Y ∈ [-25.9483, 31.5346]`, `Z ∈ [-0.2000, 16.2500]` (`58.57 × 57.48 × 16.45 m`)
- **Portability:** 44 objects (14 mesh objects, 1 3D inscription font object, 28 calibrated interior area lights, 1 identity root), 44 procedural PBR materials, 0 materialless meshes, 0 external/unpacked images.

## Baseline -> `r01` -> `r02` Changes

### Exterior Upgrades
1. **Corrected 90° Orientation Error & Removed Foreign Site Slabs:** Baseline R6 placed the main portico on the East wall and included giant sidewalks out to `100.9 × 62.5 m`. Rebuilt strictly on Purdue GIS FID 56 (`55.73 × 53.37 m`, `+0.890453° CCW`) with the grand main facade facing **South (`-Y`)** onto Oval Drive and exact 12-vertex `SC_Foundation_Limestone_Plinth` (`Z ∈ [-0.20, 0.12]`).
2. **Corrected Story Count & Vertical Datum (`Z = 0.00 m`):** Replaced baseline 3-over-basement mass with the verified **2 principal stories over raised daylight Ground/Basement level** (`G: 0.00–2.38 m`, `1F: 2.55–6.18 m`, `2F: 6.36–10.12 m`, 1994 eave `10.55 m`, 1917 eave `11.15 m`, ridge `15.65 m`, rooftop penthouses `16.25 m`, matching GIS `F01/F02/R` & 2018 LiDAR `p50/p90/p99 = 12.48/14.78/16.33 m`).
3. **Hero South Main Portico (`purdue_english_front.jpg`):** True projecting limestone border frame + upper square corner blocks, engraved 3D `"STANLEY COULTER HALL"` entablature, two smooth round tapering columns with Tuscan/Ionic bases & capitals, stepped limestone voussoir arch over arched glazed transom, paired brushed-aluminum glass double doors, 6 limestone steps, stepped cheek walls, 3 smooth cylindrical tubular steel handrails, and flanking wall sconces.
4. **True Punched Masonry Openings on All 4 Outer & 4 Courtyard Facades:**
   - **South:** 5 wide recessed bays (monumental 3-light arched-transom 2F gallery windows + 3-light 1F & G windows) + SW/SE projecting pavilions (3 paired bays each).
   - **North (1994 Addition):** NE recessed stone entrance portal with open black iron handrail + 2-story corner stairwell glass, 6 pairs (12 windows) + 1 NW single window per upper floor with sage-bronze frames & individual pale limestone sills (no false middle belt course), 6 east basement windows, brick/CMU sunken service enclosure with iron gate, 2 dark basement intake louvers, NW concrete areaway + 3 yellow bollards.
   - **East & West:** 3 pavilion return bays + SE/SW recessed limestone stairwell entrances with steps & tall stairwell windows + 7 north-run bays, step-in to 1994 north addition (1 paired bay + iconic NE 2-story corner glass over stone-framed lower window on East; 3 bays on West).
   - **Courtyard & Multi-Zone Roof:** U-shaped 1917 terracotta hipped roof with SW/SE pavilion hips, seamless inner south flat deck & 4 pale-metal louvered penthouses, 1994 north U-shaped terracotta rim enclosing recessed flat gray membrane roof, and open rectangular central courtyard (`32.1 × 15.5 m`) with brick planters, paved walk, benches, and hollow glass circular skylight drum with smooth radial mullions over the basement rotunda.

### Complete 3-Floor Walkable Interior Upgrades (`r02` QA Refinements)
1. **Strict Plan & Window Alignment:** Built directly from 2022 Purdue BOT Exhibit C floor plans (Basement, First, Second). All interior partitions sit strictly on solid brick piers (zero wall/floor clipping across any window or door); cut south entry vestibule slab opening (`1H02`) so 1st-floor slab never crosses entrance doors; removed courtyard windows behind SC 239's north projection screen wall and moved SC 231's whiteboard onto the solid east partition wall.
2. **Walkable Circulation:** Grand south entry vestibule (`1H02`) with 8 wide limestone steps & 3 open tubular brass handrails, historic terrazzo border corridors (`GH01/1H01/2H01`, `1H05/2H02`) with oak wainscoting/chair rails & glazed oak doors, 3 full switchback stairwells (`S02/S03/S04`) running Basement → 1F → 2F, and passenger elevator (`E01`) with brushed steel doors & call panels on all 3 floors.
3. **Signature Furnished Rooms:**
   - **2F Sunlit South Gallery (`2H01`)** behind the 5 monumental south windows with terrazzo border, benches, plaster pilasters, and warm globe pendants.
   - **SC 239 Lecture & Film Screening Auditorium:** 6 tiered seating rows with walnut desks & burgundy seats, raised oak dais & lectern, wide film screen + chalkboard, acoustic oak wall slats, rear projection booth.
   - **SC 231 (60-station) & North Wing Computer Labs (`179/183/189`, `277/283/289`, `G046`):** Rows of PC desks, glowing monitors, task chairs, whiteboards.
   - **SC 134 Seminar Room & SC 136 English Dept Reception/Lounge:** Reception counter, Purdue-gold sofa, legged oak coffee table, open-front bookcases filled with books, conference table.
   - **Basement Central Circular Rotunda (`GH05`) & Grad Hub (`G063/G073`):** Smooth curved limestone rotunda bathed in real daylight from the open circular courtyard skylight overhead, circular oak study table & stools, Grad Hub conference tables, mechanical room `G097` HVAC units, and furnished basement classrooms & faculty offices.
