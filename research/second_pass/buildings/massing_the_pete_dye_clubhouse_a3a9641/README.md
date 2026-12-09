# Second-Pass Research Dossier — Rank 217: The Pete Dye Clubhouse (`massing_the_pete_dye_clubhouse_a3a9641`)

## 1. Verified Building Identity & Manifest Contract
- **Asset ID:** `massing_the_pete_dye_clubhouse_a3a9641`
- **Official Name:** The Pete Dye Clubhouse (Birck Boilermaker Golf Complex — housing **Boilerhouse Prime** on Floor 2)
- **Address:** 1295 Cherry Lane, West Lafayette, IN 47906 (wrapping the 18th green of the Ackerman-Allen Golf Course)
- **Opened:** April 2025 ($20M philanthropic gift by Purdue alumni Sam & Marsha Allen)
- **Area & Program:** ~25,500 sq ft total across 2 full above-grade stories + lower-level carthouse operations; Floor 2 houses the 5,000 sq ft **Boilerhouse Prime** upscale steakhouse & outdoor terrace (developer: White Lodging; interiors & branding: **KTGY**; general contractor: **Shiel Sexton**; structural engineer: **CE Solutions**).
- **Manifest Contract (`modular/manifest.json`):**
  - `kind = massing` (**WORLD campus coordinates**, identity placement transform)
  - `file = modular/buildings/massing_the_pete_dye_clubhouse_a3a9641.blend`
  - `scene = Building_massing_the_pete_dye_clubhouse_a3a9641`
  - `collection = Asset_massing_the_pete_dye_clubhouse_a3a9641`
  - Note: Legacy Purdue GIS `OBJECTID 233` is the older 1998 clubhouse across Cherry Lane (visible in upper-left of `esri_z19_footprint_overlay.png` & `golf_complex_09.webp`) and is excluded.

## 2. Exact Georeferenced Footprint & Cardinal Orientation (100% Verified)
Locked `<= 0.0001 m` to **OSM `way/1319175917`** (`40.4387446° N, -86.9259839° W`) and verified directly against `esri_z19_footprint_overlay.png` + `ces_web_07.jpg` (`golf_complex_09.webp`):
- **Centroid:** `(-1041.8029, 1259.7072)` | **Exact Footprint:** `40.47 m × 17.43 m` (`705.35 m²`)
- **4 CCW World Vertices:**
  - `V0 (SE)`: `(-1028.9562, 1241.8380)` — nearest cart staging ramp & SE retaining terrace
  - `V1 (NE)`: `(-1019.9408, 1256.7618)` — facing main East/NE asphalt parking lot
  - `V2 (NW)`: `(-1054.6538, 1277.5707)` — nearest Cherry Lane roundabout & 3 flagpoles
  - `V3 (SW)`: `(-1063.6607, 1262.6580)` — nearest West service court & putting green
- **Local Orthogonal Architectural Frame (`O = (-1041.8029, 1259.7072)`):**
  - `+u` (`V3 -> V0`, bearing `-30.96°` ESE): long ridge axis, `u ∈ [-20.235, +20.235]` (`40.47 m`)
  - `+v` (`V0 -> V1`, bearing `+58.86°` NNE): **Entry / Parking / Cherry Lane Facade (`exterior_04.webp`, `ces_web_02.jpg`)**
  - `-v` (SSW): **Golf Course 18th-Green Hero Facade & 2F Terrace (`exterior_37.webp`, `ces_web_07.jpg`, `ces_web_08.jpg`)**
- **Vertical Datum (matching manifest `Z = [0.00, 15.65]` & photographic proportions):**
  - `F1 = 0.00 m` (Pro Shop, 19th Hole Grill, Two-Story Wine Vestibule, Locker Rooms & ADA Restroom)
  - `F2 = 4.35 m` (Boilerhouse Prime Bar, Steakhouse Dining Room, Private Dining, Outdoor Terrace)
  - Main Eave = `8.45 m` | Main Continuous Gable Ridge = `15.65 m` (`~40.3°` pitch) | Central Cross-Gables = `14.85 m`

## 3. Verified Exterior & Interior Design Program (37 Archived Primary Sources)
All 37 SHA-256-indexed primary sources are archived in `audit/massing_the_pete_dye_clubhouse_a3a9641/second_pass/sources/` (`source_index.json`):
- **Exterior (`exterior_04.webp`, `ces_web_02.jpg`, `exterior_37.webp`, `ces_web_07.jpg`, `ces_web_08.jpg`, `esri_z19_aerial.png`):**
  - Unified `40.47 m` steep dark-charcoal architectural slate-shingle gable roof with recessed NW course-side mechanical well (`u ∈ [-16.0, -9.0]`) and opposing golden-buff Indiana fieldstone central cross-gables (`+v` Entry & `-v` Course) housing monumental 2-story peaked cathedral glazing.
  - Warm golden-buff ashlar fieldstone + smooth pale Indiana limestone corner panels + bold matte-black metal projecting window boxes (four 2-story vertical bays on NE Entry facade; two 3-bay 2F cantilevered window boxes on SW Course facade).
  - Elevated 2F Boilerhouse Prime Outdoor Terrace on 4 massive square fieldstone piers (`-v`), horizontal stainless-cable bronze railing, white market umbrellas, patio dining sets, and covered dark-steel exterior egress stair (`ces_web_08.jpg`).
  - Site: curved Indiana limestone **`BOILERHOUSE PRIME | P | THE PETE DYE CLUBHOUSE`** monument wall, 3 white flagpoles (PGA of America, US Flag, Purdue Motion-P), ornamental grasses & white rose beds, entry bollards, asphalt parking lot, limestone retaining terrace, and rolling 18th green w/ flagstick & white sand bunkers.
- **Interior (`ces_web_03..06.jpg`, `ktgy_bhp_01/02/09.jpg`, `bhp_web_02/03/07.jpg`):**
  - **1F:** Grand Entry Vestibule w/ soaring **Two-Story Dark-Walnut & Backlit Mesh Wine Tower** featuring the framed **Pete & Alice Dye portrait** (`ces_web_06.jpg`) beside the open-rise oak-tread/steel cable staircase; Golf Pro Shop w/ apparel racks, club displays & course maps; 19th Hole Bar & Grill opening onto the covered 1F course patio; Golfer Locker Room & 4-wall subway-tiled ADA Restroom w/ frosted privacy window.
  - **2F (Boilerhouse Prime):** Vaulted slatted-oak acoustic cathedral ceiling & steel-teal frieze; fluted charcoal/brass Host Stand + framed Golf Scorecard Collage + vertical brass tube sconces (`ktgy_bhp_09.jpg`) beside the 4-bay backlit glass Wine Cellar (`ces_web_04.jpg`); monumental **Curved Black-Marble Cocktail & Raw Bar** on flush organic white penny-mosaic tile apron w/ 22 navy curved barstools, double-tier black-steel suspended bottle gantry w/ cascading ivy & 48 undulating warm spherical glass globe pendants (`ktgy_bhp_01.jpg`, `ces_web_03.jpg`); **Main Steakhouse Dining Room** w/ iconic gold/blue/charcoal **Purdue-plaid carpet**, layered circular walnut & amber-cove ceiling soffit, teal-velvet booths & armchairs, white-tablecloth tables, backlit Purdue golf memorabilia cubbies & brass-mesh Private Whiskey Lockers (`ktgy_bhp_02.jpg`, `bhp_web_02/03.jpg`); and **Private Dining Room** w/ book-lined portal transom, emerald drapes, boardroom table & two-sided hearth fireplace.
