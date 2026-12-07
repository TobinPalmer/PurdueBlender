# Second-Pass Architectural Research — Alpha Xi Delta (`massing_house_301841248_fe939c7`)

## 1. Building Identity & Provenance
- **Official Name:** Alpha Xi Delta — Alpha Eta Chapter House (`SOAXD`, Purdue GIS `FID 788`)
- **Address:** 519 N. University St., West Lafayette, IN 47906
- **Chapter Founded:** June 9, 1921 (Purdue University Panhellenic Association)
- **Architectural Style:** English Tudor Revival Chapter House (dark tapestry wire-cut brick lower story & NE/NW pavilions, warm cream stucco & dark-espresso half-timbered upper stories, steep gabled/hipped weathered dark-brown shingle roofs, 3 full stories + basement)
- **Asset Contract (`modular/manifest.json`):**
  - Asset file: `modular/buildings/massing_house_301841248_fe939c7.blend`
  - Scene: `Building_massing_house_301841248_fe939c7`
  - Export Collection: `Asset_massing_house_301841248_fe939c7`
  - Transform: **Identity in campus world space** (local_coordinates: false)
  - Exact GIS FID 788 bounds: `X = [-297.4690, -273.8234]` (`23.6456 m`), `Y = [241.9775, 269.7542]` (`27.7767 m`), building axis rotated `-0.41°` from cardinal E–W / N–S.

## 2. Photo-Verified Exterior Massing & Architectural Details
All four facades, all four corners, and the full roof silhouette are directly verified from **April 2026 leaf-off Google Street View (`V1`–`V9`)**, **Esri zoom-20 leaf-off aerial imagery (`A1`–`A2`)**, **Wikimedia 2008 recruitment photography (`V10`)**, and **Purdue Panhellenic 2026 chapter photos (`V11`)**:

### East Front Facade (Facing N. University St, `+X`, `27.66 m` wide)
Four distinct, richly articulated Tudor Revival bays from South (`Y=242.0`) to North (`Y=269.6`):
1. **Bay 1 — South Wing (`v00..v23`, `9.49 m` wide, recessed `2.89 m` west):**
   - Low red-brick & Indiana-limestone walled **SE outdoor stone patio terrace** extending east to the entry plane, with the **curved carved Indiana limestone monument sign** (`Alpha Xi Delta / Alpha Eta Chapter / EST. 1921` + carved Quill emblem) on a red-brick plinth right in front (`V3`, `V11`).
   - 1F red-brown tapestry brick with **3 tall glazed French doors** opening onto the SE patio.
   - 2F warm cream stucco half-timbered Tudor wall (horizontal sill & lintel rails, vertical posts, South-end diagonal X-brace) with **3 paired dark-bronze windows (`2-wide` each)**.
   - 3F steep dark-brown shingle roof slope with **2 wide hipped/gable-cheek dormers** (flat front fascia, triangular dark-trimmed stucco cheek sides, paired 2-pane windows each).
2. **Bay 2 — Central Projecting Asymmetrical Cat-Slide Entry Gable (`v22..v21`, `6.29 m` wide, projecting `2.89 m` East):**
   - South return wall (`v23..v22`): 1F brick + 2F cream stucco half-timbered wall with **1 tall narrow casement window** (`V3`).
   - Steep asymmetrical Tudor gable whose **South slope sweeps cat-slide down to 1F eave height (`~3.55 m`)** directly over the **stepped quoined Indiana limestone round-arched main entrance portal** (`V1`, `V2`, `V10`).
   - Recessed arched dark-espresso plank front door, **twin wrought-iron carriage lanterns**, concrete entry steps w/ stainless tubular handrails, **1 paired 1F casement window** north of portal, and limestone cornerstone plaque.
   - 2F & Gable Peak: cream stucco half-timbering with bold diagonal V/brace timbers, **1 paired 2F window**, and the iconic **sculpted curved Golden Alpha Xi Delta Quill emblem** across the upper gable apex (`V1`, `V2`).
3. **Bay 3 — North-Center 3-Bay Recessed Loggia Wing (`v20..v19`, `5.78 m` wide, stepped `1.15 m` west):**
   - 1F **3-bay recessed columned brick front porch/loggia** behind low brick/limestone terrace wall, divided by **2 square dark-espresso timber posts** framing **3 tall paired French double doors** (`V2`, `V10`).
   - 1F–2F Spandrel Apron: **signature basketweave/parquet brick-nogged half-timbered frieze** (alternating horizontal & vertical 3-brick panels framed by dark timber stiles & rails).
   - 2F cream stucco half-timbering with **`1 - 2 - 1` window rhythm** (single, paired, single).
   - 3F roof slope with **3 tightly spaced dormers** side-by-side (each with paired windows), topped by the main hipped N–S ridge and **central limestone-capped brick chimney** (`V1`, `V5`, `A1`).
4. **Bay 4 — NE Corner Projecting Full-Brick Gable Pavilion (`v19..v17`, `6.12 m` wide):**
   - Full 2-story dark variegated tapestry brick (`1F` & `2F` brick, NOT stucco) with **vertical 3D gold `A Ξ Δ` Greek letters** on the left brick pier (`V1`, `V5`, `V11`).
   - 1F **triple mullioned dark-bronze window (`3-wide`)**, 2F **paired window (`2-wide`)**, and 3F **steep cream-stucco half-timbered Tudor gable** with **1 paired attic window (`2-wide`)** & dark timber bargeboards.

### South, West Courtyard & North Elevations (`V4`, `V6`, `V7`, `V8`, `V9`, `A1`)
- **South Facade (`v00..v01`, `20.64 m`):** Full **3-story South Wing**:
  - East half: 1F brick (2 wide paired/triple windows), 2F cream stucco half-timbering (X-brace corner + paired/single windows), 3F cream stucco half-timbered wall (2 windows) under a clipped-gable/hipped dark-brown shingle roof (`V4`).
  - West half (SW Rear Addition): 1F brick (service door, windows, 2 wall-mounted mini-split condensers, basement stair rail, stainless exhaust vents) + **full 2F AND 3F cream-stucco walls articulated by dark-espresso horizontal belt beams & vertical corner/bay timbers** + shallow hipped dark-brown shingle roof (`V4`, `V7`, `V9`).
- **West Rear & Inner Courtyard (`v01..v14`):** C-shaped plan opening West toward the chapter parking lot (`A1`, `V7`, `V9`):
  - SW 3-story wing West wall (`12.05 m`): 1F brick + 2F/3F cream stucco w/ dark timber grid + shallow hipped roof (`V7`, `V9`).
  - SW courtyard 3-story brick/stucco stair & mechanical block (`v02..v07`, `4.31 × 3.90 m`) with flat/low-hipped roof (`A1`).
  - Inner West courtyard wall (`v07..v08`, `8.99 m`): 1F brick + 2F half-timbering + **2 West-facing roof dormers** (`A1`).
  - NW 3-story **full red-brown brick wing** rising to a **3F cream-stucco half-timbered West gable peak** (`V7`), plus a **1-story red-brown brick NW rear entry vestibule** with low dark-shingle gable roof (`v12..v15`, `V7`, `A1`).
- **North Facade (`v14..v17`, `22.16 m`):** Full-brick 1F/2F NE & NW wings, **1 North-facing 3F dormer** right beside the NE gable (`V5`, `V6`), **North-center projecting half-timbered cream-stucco cross-gable** (`A1`, `V6`), brick chimney stack, and ground-level HVAC condenser pad (`V5`).

## 3. Verified Multi-Level Interior Program (3 Full Walkable Stories)
City of West Lafayette 2022 & 2025 building permits confirm active multi-level chapter use across Basement, 1F, 2F, and 3F (`model_evidence.json`). Modeled with 100% native fixture-matched illumination and Alpha Xi Delta heritage palette (double blue, gold, warm cream plaster, dark Tudor oak & warm walnut):
- **Floor 1 (`Z = 0.55..3.95 m`):**
  - **Grand Tudor Entry Foyer & Open Oak Switchback Staircase** (behind Central Entry Gable portal): checkered marble/slate floor, arched oak vestibule door, double-blue & gold runner, carved oak switchback staircase ascending cleanly to 2F & 3F with continuous handrails & balusters, framed Alpha Eta chapter composite wall & Golden Quill heritage display.
  - **Formal Parlor / Living Room** (North-Center behind 3-bay recessed loggia & French doors): coffered dark-oak Tudor ceiling beams, carved Indiana limestone fireplace hearth w/ glowing logs & overmantel `A Ξ Δ` Double-Blue & Gold crest, woven Persian rug, tailored cream/navy tufted sofas & armchairs, baby grand piano, twin Tudor brass chandeliers.
  - **NE Sunroom / Formal Study Library** (NE Pavilion behind triple 1F window): open-front stocked walnut bookcases w/ varied-height colorful books & brass bookends, walnut study table w/ sculpted chairs & emerald-glass banker's lamps, framed Purdue heritage art.
  - **Grand Formal Dining Hall** (South Wing behind 3 SE patio French doors & South windows): dark oak wainscoting, double-blue table runners & full place settings across 4 long banquet dining tables (40+ seats), paired brass ring chandeliers, buffet sideboard & serving pass-through.
  - **Commercial Chapter Kitchen & Pantry** (SW Rear Wing): speckled quarry tile floor, stainless 6-burner commercial gas range w/ cast-iron grates, red knobs, stockpot & ducted stainless exhaust hood, central stainless prep island, recessed double-basin stainless sink w/ curved gooseneck sprayer & subway-tile backsplash, double-door commercial stainless refrigerators, upper stainless plate shelving & rear service entry.
  - **Chapter/Meeting Room & House Director Suite** (NW Brick Wing) + **1F Powder Room** & **SW Rear Fire Egress Stairwell**.
- **Floor 2 (`Z = 3.95..7.15 m`):** Double-loaded oak-trimmed residential corridor wrapping the C-plan around the Grand Stairwell & SW Rear Stairwell, **10 furnished 2-sister study-bedrooms** (warm oak beds w/ plush rounded pillows & double-blue/gold/cream duvets, desks w/ monitors/keyboards/lamps & ergonomic chairs, wardrobes, area rugs, wall art, ceiling drums), **2F Study/TV Lounge**, and **2 large tiled multi-fixture Sorority Bathrooms** (shaker-paneled oak vanities w/ recessed oval porcelain basins, chrome drains, gooseneck faucets, framed mirrors & sconces, floor-pilastered toilet stalls w/ doors & tiled showers, glazed subway tile wainscot).
- **Floor 3 (`Z = 7.15..10.05 m`):** Full walkable 3rd-story residential level (serving both the full-height 3F SW & NW wings AND the 7 dormer / 3 gable-window East & Courtyard suites!): **10 furnished 3F dorm/suite bedrooms** strictly clear of sloped interior plaster ceilings, **3F Cold-Air Sleeping Porch / Quiet Study Commons**, **3F Group Bathroom**, and guarded Grand Stairwell + SW Rear Stairwell landings.
