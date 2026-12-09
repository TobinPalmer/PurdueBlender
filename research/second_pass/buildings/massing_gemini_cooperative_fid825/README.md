# Second-Pass Research Dossier — Rank 171: Gemini Cooperative (`massing_gemini_cooperative_fid825`)

## 1. Building Identity & Manifest Contract
- **Official Name:** Gemini Cooperative (Purdue Cooperative Council men's cooperative house)
- **Address:** 172 Littleton Street, West Lafayette, IN 47906 (Chauncey Village)
- **Asset ID:** `massing_gemini_cooperative_fid825`
- **Manifest File:** `modular/buildings/massing_gemini_cooperative_fid825.blend`
- **Kind:** `detailed` (`local_coordinates = True`)
- **Scene Name:** `Building_massing_gemini_cooperative_fid825`
- **Exported Collection:** `Asset_massing_gemini_cooperative_fid825`
- **Root Empty:** `AssetRoot_massing_gemini_cooperative_fid825` at `(0.0, 0.0, 0.0)`
- **Campus Master Placement Origin (`placement_origin_xy_m`):** `[832.864968388057, -335.6691437738087]` (centroid of Purdue GIS FID 825 under project local transform `X=(lon+86.9137)*111412.84*cos(40.4274°)`, `Y=(lat-40.4274)*111040.0`)
- **Pass-1 Local Bounds Reference:** `X [-13.514, 12.032] m`, `Y [-21.216, 21.509] m`, `Z [-0.12, 13.24] m`

## 2. Historical & Institutional Background
- **Origins (ca. 1910s–1920s):** Originally constructed as a substantial Craftsman / Shingle-style residence on Littleton Street overlooking the Chauncey Hill / Wabash valley slope.
- **Alpha Chi Chapter of Kappa Alpha Theta (1920–1957):** Purchased in 1920 by the Alpha Chi chapter of Kappa Alpha Theta sorority, which occupied the house for 37 years before relocating to Russell Street in 1957.
- **Sigma Alpha Mu Fraternity (1957–1972):** Sold to Sigma Alpha Mu fraternity, which added/expanded residential capacity (including the 3-story dark-brick north residential wing).
- **Gemini Cooperative (1972–present):** Founded in **1972** (tracing cooperative roots to State House and Club 25) and established at 172 Littleton Street. Today it is the largest men's cooperative house at Purdue University by floor area, housing approximately 40–52 undergraduate members under the Purdue Cooperative Council (PCC) self-governed model (shared cooking, maintenance, dining, academics, and intramural athletics).
- **House Identity & Branding (verified from official photos `official_home_exterior.jpg`, `gallery_2.jpeg`, `gallery_4.jpeg`):**
  - Colors: Forest green, black, Purdue gold, crimson ribbon accent.
  - Crest: Black shield with gold twin-pillar chevron inside a red-and-gold ribbon reading `PURDUE UNIVERSITY • GEMINI • STUDENT COOPERATIVE ASSOC. • 1972`.
  - Pillars: **Brotherhood • Scholastics • Athletics**.

## 3. Primary Spatial & Visual Sources (`audit/massing_gemini_cooperative_fid825/second_pass/sources/`)
1. `fid825.geojson` — Purdue University GIS `BuildingShapesZip4` Feature ID 825 (`BUILDING_N = "Gemini"`, `OWNER = "COOP"`, `ADDRESS = "172 Littleton St"`, 14-vertex polygon, `Shape__Area = 492.64 m²`, `BLDG_ABBR = "SOG"`).
2. `official_home_exterior.jpg` — Official high-resolution street-facing (WNW) photograph from `geminicooperative.com`, showing the complete Littleton Street front elevation, stacked limestone-block monument wall (`EST. GEMINI 1972 / 172 LITTLETON`), covered dark-brick front porch with square brick piers, dark wood ADA ramp, secondary `GEMINI / 172 LITTLETON` lawn sign, white flagpole, dark-green trimmed boxwood hedge, cream horizontal lap siding, twin clipped-gable (jerkinhead) wings, three front roof dormers, two tall brick chimneys, and the dark red-brown 3-story brick north addition.
3. `esri_aerial_gemini_z19.jpg`, `esri_aerial_gemini_crop.jpg`, `esri_aerial_gis_overlay.jpg` — Zoom-19 Esri World Imagery orthophoto & GIS FID 825 overlay confirming exact NNE-SSW orientation (`+69.567°` long axis, WNW front facing Littleton St, ESE rear overlooking open Chauncey Hill lawn), compound reddish-brown shingle roof plan (north hipped-gable 3-story brick wing, central NNE-SSW ridge with 3 WNW dormers and 2 chimneys, twin clipped-gable cross wings, 1-story south enclosed porch/sunroom shed roof, SE octagonal firepit patio, and east rear steps/deck).
4. `gallery_1.jpeg` .. `gallery_5.jpg` — Official Gemini Cooperative photos documenting authentic house crest, jerseys, wooden 35th-anniversary paddle, recruitment banner (`gallery_4.jpeg` with interior snapshots showing wainscoting and composite portrait walls), and cooperative culture.
5. `gemini_home.html`, `gemini_about.html`, `nominatim_172_littleton.json`, `lidar_elevation_samples.json` — Official web metadata, geocoding (`40.4243523, -86.9038716`), and USGS EPQS bare-earth datum (`174.29 m`).

## 4. Calibrated Architectural Geometry (House-Aligned Orthogonal Frame)
Define the local orthogonal house frame rotated to the weighted GIS axis `θ = 69.5672°`:
- **`+U` (NNE, `69.567°`):** Along building length from South Sunroom (`U = -18.65 m`) to North 3-Story Brick Addition (`U = +18.45 m`, total length `37.10 m`).
- **`+V` (ESE, `-20.433°`):** From Littleton Street front (`-V`, WNW) toward the East rear lawn (`+V`, ESE).
- **Key Massing Volumes & Verified Exterior Features:**
  1. **South 1-Story Enclosed Sunroom / Porch (`U = -18.65..-15.55`, `V = -5.62..+8.90`):** Dark chocolate-brown brick base + wrap-around dark-trimmed casement windows under a low dark reddish-brown shed/hipped roof (`Z = 3.45..5.45 m`), opening onto an SE octagonal concrete/stone firepit patio (`v07`).
  2. **South Clipped-Gable Main Wing (`U = -15.55..-11.20`, `V = -5.65..+8.90`):** Projects `2.3 m` west of the center bay; dark brown brick 1F (`Z = 0..3.15 m`, triple window), warm cream horizontal lap siding 2F & 3F (`Z = 3.15..9.20 m`, paired 2F & attic windows), dark reddish-brown **clipped-gable (jerkinhead)** roof (`eave Z = 8.40 m`, `ridge Z = 11.25 m`, deep bracketed eaves), and the **South Brick Chimney** (`Z = 13.05 m`) rising beside the gable junction.
  3. **Center Recessed Main Block (`U = -11.20..+1.15`, `V = -3.35..+7.45`):** Dark brown brick 1F + warm cream lap siding 2F under a steep NNE-SSW gable roof (`eave Z = 6.25 m`, `ridge Z = 11.45 m`) with:
     - **Three WNW Roof Dormers** matching `official_home_exterior.jpg`: north small shed dormer, broad 3-window center shed dormer directly beneath the **North-Center Brick Chimney** (`Z = 13.00 m`), and south small shed dormer.
     - **Covered Dark-Brick Front Porch** (`U = -8.0..-2.6`, `V = -5.85..-3.35`) with stout square dark-brick piers, deep dark-brown fascia beam, flat/low-pitched roof, centered concrete/brick steps with dark handrail, Craftsman double glazed front door w/ sidelights, and adjacent boulder.
     - **Long Dark-Wood ADA Wheelchair Ramp** (`U = -15.6..-8.0`, `V = -6.85..-5.85`) with vertical pickets, handrail, dark-wood **`GEMINI / 172 LITTLETON`** lawn sign, and white **U.S. Flagpole**.
     - **Large Trimmed Dark-Green Boxwood Hedge** north of the porch (`U = -2.4..+1.2`, `V = -5.5..-3.6`).
     - **East Rear Porch / Service Deck & Steps** (`U = -8.0..-2.5`, `V = +7.45..+9.6`) overlooking the rear lawn.
  4. **North Clipped-Gable Main Wing (`U = +1.15..+6.35`, `V = -5.65..+10.45`):** Mirrors the south clipped-gable projection on the WNW street front (`V = -5.65`) and projects ESE into the rear dining bay (`V = +10.45`, matching `v01-v02-v03-v04`), with dark brown brick 1F, warm cream lap siding 2F & 3F, and a WNW-ESE **clipped-gable (jerkinhead)** roof (`eave Z = 8.40 m`, `ridge Z = 11.25 m`).
  5. **North 3-Story Dark-Brick Addition (`U = +6.35..+18.45`, `V = -4.90..+3.05`):** Full 3-story dark chocolate-brown brick volume (`Z = 0..8.60 m`, set slightly back ~0.75 m east of the north cream gable per `official_home_exterior.jpg` & `esri_aerial_gemini_crop.jpg`), punched 1F/2F dark-sash windows, signature **3rd-story continuous dark-wood-trimmed clerestory ribbon window band** right under the deep overhanging dark reddish-brown **hipped-gable roof** (`eave Z = 8.55 m`, `ridge Z = 11.45 m`, triangular hip facets on N & S ends).
  6. **Front Lawn Monument Wall:** Stacked weathered limestone-block wall with two capped stone piers, engraved limestone centerpiece **`EST.   GEMINI   1972 / 172 LITTLETON`**, stone-edged mulch bed, and uplights on the SW front lawn.

## 5. Planned 3-Story Walkable Interior Program (`r01`)
All three floors are fully enclosed, watertight, illuminated by 100% invisible native Cycles AREA lights + physical fixtures, and furnished with custom packed RGBA textures, beveled cushions, and curved ergonomic chairs:
- **1st Floor (`Z = 0.65 m` raised above foundation water-table):**
  1. **Grand Craftsman Foyer & Main Oak Staircase** — oak floors, dark walnut wainscoting, coffered beams, framed `GEMINI COOPERATIVE 1972` heritage crest & pledge-class composite boards, entry bench, sweeping baluster stair to 2F.
  2. **Formal Chapter Living / Great Room** (South Wing) — brick hearth fireplace w/ carved oak mantel & framed `GEMINI 35th` paddle/crest plaque, tufted leather & forest-green sofas around woven Craftsman rug, oak coffee table, trophy cabinet, piano.
  3. **South Sunroom & Game Lounge** (`U = -18.5..-15.6`) — wrap-around sunlit windows, full-size oak & green-felt billiards/pool table with overhead shaded lamp, lounge seating, wall-mounted TV.
  4. **Grand Co-op Dining Hall** (North-Center Wing `U = +1.1..+6.3`, `V = -5.3..+10.1`) — long communal oak dining tables seating 40+, curved dining chairs, wainscot walls lined with framed Gemini class composites, serving buffet pass-through, Craftsman chandeliers.
  5. **Commercial Co-op Kitchen & Pantry** (`U = +6.4..+13.8`) — 6-burner stainless range & exhaust hood, double commercial refrigerators, dual stainless prep islands, deep triple-basin dish sink, stocked wire metro racks, co-op **Weekly Cook & Chore Roster Board**.
  6. **1F Academic Study / Computer Room & ADA Restroom** (`U = +13.9..+18.1`) — study carrels w/ monitors & desk lamps, filled bookshelves, dry-erase whiteboard, north egress stairwell, and 1F restroom.
- **2nd Floor (`Z = 3.75 m`):**
  - Central NNE-SSW oak hallway connecting main house and north brick wing (with framed intramural jersey displays & both main and north egress stairs).
  - **6 Furnished 2-Man Brotherhood Study-Bedrooms** (loft/bunk beds with pillows & forest-green/gold comforters, dual desks w/ monitors/laptops/lamps/ergonomic chairs, dressers, closets, rugs).
  - **2F Front Study / Library Lounge** overlooking Littleton St above the porch.
  - **2F Multi-Fixture Communal Brotherhood Bathroom** (tiled floor, 4 recessed undermount vanity sinks w/ gooseneck faucets & continuous mirror, tiled shower stalls w/ glass doors, toilet stalls).
- **3rd Floor (`Z = 6.85 m`):**
  - **3F Attic Dormer Commons / Cold-Dorm Study Loft** under sloped timber-beam ceiling with glowing dormer window alcoves, sectional sofa, study tables.
  - **4 Furnished Attic & North-Wing 3F Bedrooms** (clipped-gable suites + north-wing ribbon-window rooms) + **3F Shared Bathroom** + north egress stair termination.
