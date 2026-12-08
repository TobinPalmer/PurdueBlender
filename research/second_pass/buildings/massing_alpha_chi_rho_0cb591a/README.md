# Rank 107: Alpha Chi Rho Fraternity — Alpha Phi Chapter (`massing_alpha_chi_rho_0cb591a`)

## 1. Identity & Location
- **Official Name:** Alpha Chi Rho Fraternity — Alpha Phi Chapter ("The White House", `BLDG_ABBR = SOACR`)
- **Street Address:** 27 N. Russell St., West Lafayette, IN 47906 (SW corner of W. First St. & N. Russell St.)
- **Chapter History:** Alpha Phi Chapter founded at Purdue University in 1936; historic 1928 Colonial Revival white horizontal-sided chapter house expanded with a 3-story South residential wing, 3-story West rear residential wing & red-brick stair tower, and 1-story SW courtyard addition.
- **Official Footprint:** Purdue BuildingShapes ArcGIS **FID 775** (14 vertices, `494.29 m²`), cross-checked against Indiana 2018 LiDAR Footprint **OBJECTID 410090** (`484.54 m²`).

## 2. Coordinate & Manifest Contract (Strictly Preserved)
- **Asset File:** `modular/buildings/massing_alpha_chi_rho_0cb591a.blend`
- **Scene:** `Building_massing_alpha_chi_rho_0cb591a`
- **Collection:** `Asset_massing_alpha_chi_rho_0cb591a` (zero stray `Render_Setup` objects or cameras)
- **Root Empty:** `AssetRoot_massing_alpha_chi_rho_0cb591a` at `(0, 0, 0)`
- **Coordinate Space:** **Campus World Space (`identity`, meters)** using `X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040`.
- **Exact Footprint Bounds (FID 775):** `X ∈ [-504.4718, -476.1495]` (`28.32 m`), `Y ∈ [-276.8472, -249.9472]` (`26.90 m`), axis tilt `θ = -0.400°` (nearly pure N–S / E–W orthogonal!).

## 3. Measured 2018 3DEP LiDAR NDHM Heights (`in2018_29951885_12_ndhm.tif`)
The first-pass massing severely underestimated the building at `6.2 m` / `7.62 m` (2 stories). The real building measured by 2018 Indiana 5-ft QL2 3DEP LiDAR NDHM and verified across 9 encircling Street View photos (`sv_01..sv_09`, incl. April 2026 leaf-off) is a full **3-story + basement** chapter house:
- **Red-Brick Foundation Water Table:** `Z = 0.00 .. 0.65 m` above grade (full perimeter, w/ recessed basement windows)
- **East Front 2-Story Portico (`V05–V06–V07`):** Flat roof deck `Z = 7.45 m`, full-width 3F white picket balcony rail top `Z = 8.50 m`
- **Main North E–W Colonial Block:** Eave `Z = 9.85 m`, E–W gray asphalt shingle gable ridge `Z = 11.65 m` (with centered East white louvered pediment gable)
- **South 3-Story Wing (`V07–V08–V09–V10`):** Signature wrapping F2/F3 gray-shingled pent-eave overhang at `Z = 6.95 m`, main 3F eave `Z = 9.75 m`, N–S hip/gable ridge `Z = 10.75 m`
- **West 3-Story Raised Rear Wing (`X ≈ -501.7..-495.5`):** Eave `Z = 10.35 m`, E–W ridge `Z = 12.40 m` (SW South gable ridge `Z = 12.10 m`), with recessed 2F & 3F corner balconies at both NW and SW corners
- **West 3-Story Red-Brick Stair Tower (`V00–V01–V02–V03`):** Eave `Z = 10.35 m`, white pediment gable peak `Z = 11.65 m`, 3 white limestone stringcourses & proud white `☧` (Chi-Rho Labarum) monogram on upper West brick face
- **SW 1-Story Courtyard Addition (`V10–V11–V12–V13`):** Flat dark-capped roof `Z = 4.55 m`
- **North Exterior Red-Brick Chimney (`First St.`):** Stepped masonry shaft rising to `Z = 12.15 m`

## 4. Exterior Architectural Inventory (Verified 1:1 vs `sv_01..sv_09` & `esri_z20`)
1. **East Front Facade (N. Russell St., `sv_01`, `sv_02`, `sv_03`, `sv_06`, `sv_07`):**
   - Crisp white horizontal clapboard siding over red-brown brick foundation water table.
   - **Broad 2-Story White Colonial Portico:** 4 tall square paneled white wood columns, F1 white vertical picket railings flanking a wide 7-step concrete entry stair w/ black iron handrails; recessed silver-gray paneled entry door w/ flanking glass sidelights, `27` address plaque, **raised deep-garnet `A X P` serif letters** centered above door, 2 garnet-shuttered F1 windows, 3 paired 6-over-6 F2 windows (unshuttered under portico), full-width 3F white balcony rail w/ dark `ALPHA CHI RHO` plaque, and centered white horizontal-sided triangular gable pediment w/ louvered apex vent.
   - **South Wing East Facade:** 4 evenly spaced deep-garnet-shuttered windows on F1, 4 on F2, wrapping gray-shingled pent-eave roof overhang between F2 & F3, and 4 garnet-shuttered windows + 1 small square stairwell window on F3.
2. **North Facade (W. First St., `sv_03`, `sv_04`, `sv_05`):**
   - Low concrete/block retaining wall along First St. + **NE corner red-brick & Indiana limestone `ALPHA CHI RHO` monument sign** (`sv_03`).
   - 1F projecting 3-sided polygonal white bay window w/ flat roof cap & basement glass-block window below; adjacent **1F gabled side entrance porch** (2 white Tuscan columns, triangular pediment, deep-garnet paneled door, concrete steps) + 2F projecting stair landing bay window; stainless commercial kitchen make-up air/exhaust housing; full-height stepped **red-brick exterior chimney**; 3F raised West dormer/clerestory band (3 windows).
3. **West Rear Facade (`sv_05`, `sv_08`):**
   - Iconic **3-story projecting variegated red-brick stair tower** (`V00–V03`) accented by **3 horizontal white limestone stringcourses**, white horizontal-sided triangular gable peak, rear grade door & raised white **`☧` (Chi-Rho / Labarum)** fraternity emblem.
   - Open recessed **2F & 3F corner balconies** on BOTH NW and SW corners with white square posts, vertical railings & glazed balcony doors; paired 1F windows & concrete steps w/ iron rail.
4. **South & SW Courtyard Facades (`sv_06`, `sv_08`, `sv_09`):**
   - South end of South Wing: blank white 1F wall above brick plinth, 2 unshuttered F2 windows, continuous wrapping pent-eave overhang, 2 unshuttered F3 windows.
   - SW Courtyard: 1-story flat-roofed white wing (2 windows), 4-bay recessed 2F & 3F walls above, SW gabled 3F rear wing w/ corner balconies, and **black steel exterior fire-escape staircase** descending from 3F -> 2F -> courtyard along the South Wing West wall.

## 5. Multi-Level Walkable Interior Program (4 Levels: Basement + 1F + 2F + 3F)
Designed to match every real exterior window, door, chimney, bay window, kitchen exhaust duct, and stair tower 1:1 (zero blocked exterior glazing, zero raw brick indoors except cased fireplace hearth, 100% native Cycles illumination):
- **Basement (`Z = -2.45 .. +0.35 m`):** Chapter Ritual & Brotherhood Hall ("The Crow's Nest" w/ garnet/gold Alpha Chi Rho `☧` crest banner, raised oak dais, lectern & chapter benches), Brother Game & Billiards Rec Lounge (regulation pool table w/ 3-shade garnet/gold pendant, leather sectional on woven rug, wall cue rack, Purdue art), and Commercial Laundry & Mechanical Room (washers/dryers, folding tables, carts).
- **First Floor (`Z = 0.65 .. 3.60 m`):**
  - **Grand East Entry Foyer** (behind `27` portico doors): checkered marble/hardwood entry, grand switchback walnut/white staircase rising cleanly to 2F & 3F, framed Alpha Chi Rho `☧` Crest Banner & Composite Portrait Wall, welcome console w/ brass lamp & botanical urn.
  - **Formal Parlor & Library Lounge** (NE corner w/ projecting North 3-sided polygonal bay window & East window): coffered white ceiling beams, carved white/walnut Colonial fireplace aligned with the real North brick chimney (with glowing embers & firewood!), deep-garnet Chesterfield sofas, emerald accent chairs, stocked walnut bookcases & Persian rug.
  - **Formal Dining Hall** (South Wing 1F, sunlit by 4 East garnet-shuttered windows, blank South wall backing a long walnut trophy/buffet sideboard!): 3 long walnut banquet tables w/ deep-garnet runners, porcelain dinnerware & 18 contoured dining chairs under twin brass chandeliers.
  - **Commercial Fraternity Kitchen** (North-West 1F directly aligned with the real North stainless make-up air/exhaust unit & SW 1-story courtyard prep wing!): epoxy commercial floor, horizontal subway-tile backsplash, 6-burner gas range w/ framed oven doors & stainless exhaust hood, true 3D punched recessed double stainless commercial sink w/ under-sink cabinet doors & pre-rinse sprayer, stainless prep island & twin reach-in refrigerators.
  - **1F Powder Room & West Brick Stair Tower Lobby** (connecting straight into the projecting `V00–V03` brick fire stair!).
- **Second Floor (`Z = 3.75 .. 6.65 m`):**
  - **2F Brother Study & Collaboration Lounge** (behind the 3 paired East portico F2 windows): oak study desks w/ laptops & green banker's lamps, tufted garnet lounge armchairs, stocked bookcases & framed Purdue art.
  - **2F Tiled Multi-Fixture Community Bathroom** (cleanly clear of exterior windows): glazed subway-tile wainscot strictly below window sills, walk-in glass-enclosed tiled showers on solid interior wall, 3-basin Shaker oak vanity w/ **true 3D punched hollow recessed porcelain sink basins**, chrome drains, curved goosenecks, bronze mirror & 3 floor-pilastered toilet stalls.
  - **Subdivided & Furnished 2F Brother Suites** (South Wing, NW & SW wings w/ direct access to the real NW & SW 2F corner balconies!): partition walls, cased oak doors, grounded twin beds w/ garnet/navy duvets, study desks/chairs, 2-door walnut/oak wardrobes, area rugs & framed art.
- **Third Floor (`Z = 6.80 .. 9.65 m`, Sealed Continuous Ceiling Over All Stairwells):**
  - **3F Cold-Air Bunk Dormitory** (South Wing 3F & East upper rooms): solid oak double bunk beds w/ twin-stile ladders, guardrails & alternating garnet/navy bedding.
  - **3F Portico Balcony Lounge & Study** (opening directly onto the real full-width 3F East Portico Roof Balcony!).
  - **Stacked 3F Tiled Community Bathroom** + **Subdivided 3F West Brother Suites** (opening onto the real NW & SW 3F corner balconies!) + **Enclosed West Brick Stair Tower** (`V00–V03`) & **Main Switchback Stairwell** w/ code-compliant guardrails, sloped plaster soffits, grounded mid-landing columns & sealed continuous 3F ceilings.

## 6. Primary Sources Inventory
All 14 curated primary visual, GIS, and LiDAR files are archived under `audit/massing_alpha_chi_rho_0cb591a/second_pass/sources/` and indexed in `source_index.json`.
