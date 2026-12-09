# Sigma Pi (`massing_house_301836568_0fbca0e`) — Second-Pass Discrepancy Checklist

Status key: **resolved** (evidence decides), **interpretation** (reasoned architectural choice), **estimate** (system-consistent fill where occluded), **open** (unverified).

All coordinates below are in **Purdue campus world metres** (`+X` east, `+Y` north, `+Z` up, origin at `(-86.9137, 40.4274)`; `massing` asset with `placement_transform: identity`, `AssetRoot` at `(0, 0, 0)`, `z = 0.00 m` at surrounding sidewalk/lawn grade `622.83 ftUS = 189.84 m NAVD88`). Source IDs match [`../../../../audit/massing_house_301836568_0fbca0e/second_pass/reference_index.json`](../../../../audit/massing_house_301836568_0fbca0e/second_pass/reference_index.json).

---

## D1. 180-degree East-vs-West street-frontage inversion in first-pass asset (`R5-BASELINE`, `build_massing_house_301836568_0fbca0e.py` lines 217–345): resolved
- **Baseline defect:** `build_massing_house_301836568_0fbca0e.py` assumed *"The eastmost long frontage faces Russell Street based on the source coordinates"* and placed the main entry door, flat canopy, divided casements, and all 41 Tudor half-timber beams on the **East rear parking-lot edges (`E4`, `E6`, `E8` at `X = -420.4..-419.6 m`)**, leaving the actual **West Russell Street facade (`X = -439.1 m`)** as a blank plain-stucco/brick rear wall with sparse generic windows!
- **Evidence (`SITE-FID776-OVERLAY`, `OSM-301836568`, `BNW-2006`, `ETA-2004-P6`, `HC-2004-14`, `HC-2004-FP`, `IND-ORT-2023`, `IND-ORT-2005-2018`):**
  - `130 N. Russell Street` sits on the **East side of N. Russell Street** (`street centerline X ~ -454 m`) at the **SE corner of N. Russell St & 2nd St** (`sand volleyball court immediately North at Y = -145..-132 m`).
  - The **principal Tudor street frontage faces due WEST (`-X`, `V14..V35` at `X = -439.16..-438.44 m`)** onto N. Russell Street; the **open 3-bay brick porch & shed dormer (`F-N1`) face due NORTH (`+Y`, `V35–V00` at `Y = -146.56 m`)** onto 2nd Street; the **2-dormer brick slope, South Entry Court (`Σ Π` lawn), and `G-SE` half-timber gable face due SOUTH (`-Y`, `V14..V09`)**; and **`X = -428.9..-419.6 m` (`V00..V09`) faces EAST (`+X`)** onto the rear service alley and parking lot.
  - **Required correction:** Move the entire street-front Tudor composition, entrances, and West gables/dormers to **`F-W` (`-X`)**, remove the fictitious `1.6 m` East canopy on `E4` (which bloated `bounds_world_m` East to `-417.97 m`), and organize every elevation according to its true cardinal bearing.

## D2. Melted IDW LiDAR blanket & flat `9.35 m` box shell vs. true mansard-deck + multi-gable Tudor roof (`R5-BASELINE`): resolved
- **Baseline defect:** Extruded the 36-vertex `FID 776` ring vertically to a uniform flat top at `z = 9.35 m` and floated a smoothed `0.9 m` IDW mesh (`SigmaPi_Roof_Surface_LiDAR_2018_Interpolated`, `z = 9.49..12.57 m`) over it like a wavy cloth with gaps exposing flat stucco triangles underneath (`R5-BASELINE`).
- **Evidence (`LIDAR-2018` RANSAC plane fits, `IND-ORT-2012`, `IND-ORT-2023`, `IND-ORT-2005-2018`, `BNW-2006`, `ETA-2004-P6`):**
  - Sigma Pi's roof is a crisp **steeply pitched Tudor cross-gable & dormer roof (`42.5°–45.3°` architectural asphalt-shingle slopes)** surrounding a **central T-shaped flat black EPDM membrane upper deck (`z = 12.12–12.27 m`, `RMS = 0.016 m`)**:
    1. **T-Shaped Flat Upper Deck (`z = 12.12–12.27 m`):** N–S stem `X = -435.4..-431.8 m, Y = -174.5..-149.8 m` (`z = 12.27 m` N sloping gently to `12.08 m` S) + E–W crossbar `X = -435.4..-423.4 m, Y = -170.3..-162.3 m` (`z = 12.14–12.21 m`), bounded by low metal gravel-stop flashing and carrying low rooftop mechanical vents/hatches (`z ~ 12.35–12.55 m`).
    2. **6 Cross-Gables:**
       - **`G-NW` (`V35–V34`, West, `Y = -146.59..-152.64 m`) & `G-NE` (`V00–V01`, East, `Y = -146.54..-152.63 m`):** continuous E–W ridge at `Y = -149.61 m`, **`z = 12.02–12.06 m`**, `44.3°` North/South slopes (`eaves z = 6.55 m` on West/North, `~9.05 m` on East).
       - **`G-WC` (`West Central`, `Y = -159.00..-164.80 m`):** E–W ridge at `Y = -161.90 m`, **`z = 12.15 m`**, `~44.3°` slopes (`eave z = 6.55 m`).
       - **`G-SW` (`1989 SW Brick Catslide Gable`, `V15–V14`, `X = -439.04..-430.64 m, Y = -170.85..-179.71 m`):** E–W ridge at `Y = -175.30 m` rising **`0.65 m` above the flat deck to `z = 12.85 m`** (`M` LiDAR!); `45.3°` South slope to `z = 8.45 m` eave (`V14–V13`), and steep **`~59°` North catslide slope** sweeping down to **`z = 4.05 m`** over the SW arched brick entry porch!
       - **`G-SE` (`1989 SE Tudor Gable`, `V10–V09`, `X = -426.62..-420.05 m, Y = -175.94 m`):** N–S ridge at `X = -423.33 m`, **`z = 12.31 m`**, `42.5°` East slope (`eave z = 8.50–9.48 m`) and `~50°` West slope (`eave z = 8.85 m`).
       - **`G-E1` (`1989 East Cross-Gable`, `V04–V05`, `Y = -158.79..-164.99 m, X = -419.65 m`):** E–W ridge at `Y = -161.90 m`, **`z = 12.10 m`** (`aligned opposite G-WC`).
    3. **8 Dormers:** `1` wide North shed dormer **`SD-N`** (`X = -437.6..-431.8 m` on `G-NW` North slope), `4` West gabled dormers **`D-W1..D-W4`** (registered directly to `FID 776` notches `V31–V30`, `V27–V26`, `Y=-165.3..-167.3`, `V19–V18`), `2` South gabled dormers **`D-S1, D-S2`** on `G-SW` South slope, and `1` East gabled dormer **`D-E1`** (`Y ~ -153.8 m` on `V02–V03`).
    4. **2 Masonry Chimneys (`LIDAR-2018` & `IND-ORT-2012`):** **`CH-1`** red-brick rectangular stack at `X = -432.6 m, Y = -156.1 m` (**`z_top = 12.65 m`**) and **`CH-2`** square masonry boiler flue at `X = -429.0 m, Y = -156.1 m` (**`z_top = 12.61 m`**).

## D3. Incorrect wall heights, missing 3rd-story gable/dormer habitability & uniform 3-row window grid: resolved
- **Baseline defect:** Placed `15` identical 3-story stacks (`z = 1.85, 4.55, 7.80 m`) of `1.35 x 1.55 m` cyan boxes around every polygon edge `>= 5.0 m`, ignoring gables, dormers, stepped stairwells, open porch bays, and F1 vs F2/F3 floor heights.
- **Evidence (`BNW-2006`, `ETA-2004-P6`, `B93-2006`, `HC-2004-14`, `HC-2004-FP`, `DEBRIS-1960`):**
  - **1912 North & West Tudor Facades (`F-N1` & `F-W` Zones W1–W4):** **2 full vertical wall stories (`F1` brick `z = 0.92..3.55 m`, `F2` stucco/half-timber `z = 3.55..6.55 m`) + habitable `F3` attic/3rd deck (`z = 6.55..9.05 m` windows) housed inside cross-gables and dormers** above a **`z = 6.55 m` main West/North eave**!
  - **Two Diagonally Stepped 4-Window Stairwell Runs (`F-W` Zone W2 `Y = -154.3..-156.7 m` and Zone W4 `Y = -167.8..-170.2 m`):** Both climb northward-to-southward in 4 distinct vertical steps inside the half-timber panels (`B93-2006`, `HC-2004-FP`).
  - **`G-SW` 1989 Brick Catslide Facade (`F-W` Zone W5):** Full 3-story dark-brick gable wall (`z = 0.92..12.85 m`) with **zero** stucco/half-timbering: F1 wide segmental brick arch + `2` `2-light` windows, F2 `3` `2-light` windows, and F3 `2` `2-light` windows (`BNW-2006`).
  - **1989 East & South Wings (`F-S1`, `F-S2`, `F-S3`, `F-E2`):** Higher eaves (`z = 8.45–9.48 m` per `LIDAR-2018`) accommodating 2.5–3 stories under `42.5°–45.3°` slopes and dormers.

## D4. Missing signature entrances, NW 3-bay open brick corner loggia & ornamental reliefs: resolved
- **Baseline defect:** Modeled only one generic box door on the wrong (East) side; omitted both real West entrances, the NW open corner loggia, the 1-story brick bay window, the South courtyard entrance, the carved plaque, and the illuminated cross.
- **Evidence (`BNW-2006`, `ETA-2004-P6`, `HC-2004-14`, `HC-2004-FP`, `BANNER-DETAILS`, `IND-ORT-2023`):**
  1. **NW Open Corner Brick Loggia (`F-N1` & `G-NW`, `X = -439.14..-431.7 m, Y = -149.6..-146.56 m`):** Open 1-story dark-brick porch (`1` wide West bay + `3` wide North bays between square brick piers over a `1.35 m` fieldstone base wall).
  2. **`G-NW` 1-Story Rectangular Brick Bay Window (`Y = -149.7..-152.6 m`):** Projects `~0.45 m` West with `3-light` front casements, `1-light` North return, and pale limestone cornice cap (`z ~ 3.35 m`).
  3. **1912 Historic West Entrance (`Y ~ -157.7 m`):** Recessed **crimson-red paneled wood door** (`z = 0.92..3.02 m`) sheltered by a **steep `~48°` shingled gabled timber hood** (`ridge z ~ 3.95 m`) on heavy dark-wood knee brackets, with the **carved white/gold limestone Sigma Pi Coat-of-Arms shield plaque** mounted on the brick wall just north (`Y ~ -155.8 m, z ~ 2.15..2.85 m`).
  4. **1989 SW Ceremonial Arched Entrance (`Y = -171.3..-174.3 m`):** `~3.0 m`-wide **segmental soldier-brick arch** recessed `~1.8 m` under the sweeping catslide roof, crowned by the **illuminated red-and-gold Sigma Pi Greek Cross** (`z = 3.65..4.35 m`).
  5. **South Courtyard Entrance (`F-S2`, `V12–V11`, `X ~ -428.6 m, Y = -173.25 m`):** Recessed court entrance served by walkway from South parking lot (`IND-ORT-2023`).

## D5. Half-timber pattern (`XX` spandrels + king-post collar trusses vs. random giant X-braces): resolved
- **Baseline defect:** Placed giant `3.0 m`-tall X-braces across blank upper wall panels on the East side (`build_massing_house_301836568_0fbca0e.py` lines 316–321).
- **Evidence (`BNW-2006`, `B93-2006`, `ETA-2004-P6`, `DEBRIS-1960`):**
  - There are **NO full-story giant X-braces** anywhere on Sigma Pi.
  - Instead, all half-timbered walls use **regular vertical dark-brown studs (`~0.15 m` wide, `~0.75–0.90 m` spacing)**, with **compact `~0.80 m`-tall double St. Andrew's cross (`XX`) balustrade panels strictly in the F2 under-window spandrel zone (`z = 3.62..4.42 m`)** beneath every F2 `2-light` window on `F-N1`, `G-NW`, `G-WC`, and `Zone W4`!
  - Both `G-NW` and `G-WC` (`and G-SE` interpretation) carry **deep `0.45 m` timber bargeboards with decorative curved-brace king-post & collar-beam trusses** in the gable peak!

## D6. Wrong material palette (warm tan stucco & cyan glass vs. cream roughcast stucco, espresso timber & dark red-brown brick): resolved
- **Baseline defect:** Used warm tan stucco `(0.68, 0.60, 0.49)`, pale brown brick, and bright cyan-blue opaque glass `(0.12, 0.22, 0.29)`.
- **Evidence (`HC-2004-14`, `HC-2004-FP`, `BNW-2006`, `ETA-2004-P6`, `IND-ORT-2012`):**
  - **Stucco:** Crisp **warm off-white / pale cream pebble-dash roughcast stucco** (contrasting sharply against dark timber).
  - **Half-timber, fascias, bargeboards & window frames:** **Deep espresso / dark chocolate brown** painted wood & dark-bronze anodized window frames.
  - **F1 & `G-SW` Brick:** **Dark red-brown / russet-clinker wire-cut brick** with dark mortar and pale buff Indiana limestone sills/caps.
  - **Foundation / Plinth:** Multi-hued grey/tan/rust **glacial fieldstone** with smooth light-grey cast-stone/concrete coping.
  - **West Main Door (`Zone W2`):** Vivid **crimson red** painted wood (`HC-2004-14`, `ETA-2004-P6`).
  - **Roofs:** **Charcoal/weathered-slate architectural asphalt shingles** on pitched slopes & dormers vs. **matte black/charcoal EPDM membrane** on the central T-shaped flat upper deck.

## D7. Outside-`FID 776` features & critical `no_footprint_regression` / `sp_render` / world-space gates: resolved
1. **Campus World Space (`placement_transform: identity`):** Keep `AssetRoot` at `(0, 0, 0)` identity and keep all vertex coordinates in **campus world space** (`X ~ [-439.4, -419.6] m, Y ~ [-179.9, -146.5] m`). Never center geometry near `(0, 0, 0)`.
2. **`no_footprint_regression` gate vs. West Terrace & NE 1-Story Annex:**
   - **NE 1-Story Flat-Roofed Service Annex (`X = -428.9..-421.9 m, Y = -158.8..-153.2 m, z ~ 4.25 m`):** Visible in `IND-ORT-2012` and `IND-ORT-2023`, but omitted from official Purdue GIS `FID 776`. **Do NOT extrude building geometry into this NE notch outside `FID 776`** so the 36-vertex `FID 776` footprint match passes without regression; model a clean service door/transom on `V02–V03` / `V03–V04` instead.
   - **West Fieldstone Terrace (`X = -441.5..-439.1 m` in reality vs. `manifest` `source_bounds_world_m` `X_min = -439.44 m`):** Keep structural walls strictly on `FID 776` (`gables X = -439.04..-439.15 m`, `recessed bays X = -438.44..-438.68 m`), model the `z = 0.00..0.92 m` fieldstone plinth + `0.92..1.04 m` limestone sill along the West/North base, and keep any West entry step/terrace projection within **`X >= -439.44 m`** (`<= 0.30–0.40 m` proud of `V35`) unless coordinator bounds tolerance explicitly excludes steps (`modular/AGENTS.md` line 114). Likewise omit the freestanding NW diagonal lawn monument sign (`X ~ -449 m, Y ~ -141 m`, `10 m` outside `FID 776`).
3. **`sp_render.py` ground constraint (`z >= 0.00 m`):** Baseline R5 had `min_z = +0.075 m` (shell bottom at `+0.25 m`, floating slightly!). Extend the fieldstone foundation/brick base cleanly down to **`z = 0.00 m` exactly** (`never < 0.00 m`, so `SP_Ground` sits flush at grade with neither a floating gap nor a sunken plinth).
4. **Full interior & through-glazing layout (`AGENT.md` 10/10 exterior + interior target; [`interior_layout.md`](interior_layout.md)):** Current R5 is a hollow single-skin shell (`interior_status: none`) with opaque cyan boxes. Replace with reflective/transmissive dark glazing and the full verified 3-deck interior layout (`+0.92, +3.55, +6.55 m` in 1912 wing; `+0.92, +4.05, +7.05 m` in 1989 wing — cutting stairwell voids `Y = -153.4..-157.2 m` and `Y = -167.4..-170.8 m` through both `2F` and `3F` slabs so **zero** slab ever cuts across the 8 stepped stairwell windows, and omitting the below-grade basement below `z = 0.00 m`).

## D8. Hollow R5 interior (`interior_status: none`) & `etadata2005.pdf` p. 1 Lilly Hall foyer misattribution: resolved
- **Baseline & inventory issue:** R5 has zero interior slabs, rooms, or stairs, and the earlier exterior-only inventory note listed `etadata2005.pdf` p. 1 (`showing green marble columns, checkerboard terrazzo, stainless rail, and a DIRECTORY board`) as Sigma Pi's foyer staircase.
- **Evidence (`INT-1912-STAIR-FORMAL` through `INT-BASEMENT-SCHOLARSHIP`, `ETA-2005-NEWS`, `PURDUE-OCH-SOSP`, `TIPP-PARCELS2-OWNER`):**
  1. Extracting the native `1911×969 px` JPEG from `etadata2005.pdf` p. 1 alongside its caption (*"Just last weekend the entire house showed up to paint an entire hallway in Lilly Hall of Life Sciences"*) proves that photo shows **Lilly Hall of Life Sciences' lobby**, NOT Sigma Pi.
  2. Genuine chapter interior photographs (`2004–2006`) verify Sigma Pi's true 3-deck above-grade interior (`interior_layout.md`): the 1912 West Foyer & dark-oak dog-leg staircase (`Zone W2`), 1912 Formal Living Room (`CH-1` brick fireplace + hammered-copper hood, 3-sash diamond-leaded interior window, NW 6-window bay/loggia alcove, black leather sofas), `1F` Billiards/Foosball Room (`G-WC` + `Zone W4`, including the `0.52 m` West wall step at `Y = -164.80 m`), 1989 SW Royal-Purple Donor Lobby & golden-oak turned-baluster staircase, `G-SW` Scholarship Room, `112 m²` SE Chapter Dining Hall (`2×4` ceiling grid, fans, banquet rows, burgundy restaurant chairs, `F-S2` `EXIT` door), NE Commercial Stainless Kitchen, and `2F`/`3F` VCT residential corridors serving `10×12 ft` single bedrooms (`PURDUE-OCH-SOSP`).
