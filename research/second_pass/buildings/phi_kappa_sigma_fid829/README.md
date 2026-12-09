# Architectural Research Dossier: Phi Kappa Sigma Fraternity (Alpha Xi Chapter)

- **Asset ID:** `phi_kappa_sigma_fid829`
- **Campus Rank:** 182
- **GIS Feature:** Purdue ArcGIS `FID 829` (`BUILDING_N = "Phi Kappa Sigma"`)
- **Street Address:** 234 Littleton Street, West Lafayette, IN 47906/47907
- **Chapter Designation:** Alpha Xi Chapter of Phi Kappa Sigma ("Purdue Skulls"), founded 1905; chapter house constructed circa 1927 (notable alumnus: Apollo 1 astronaut Roger B. Chaffee).
- **Coordinate System:** Campus World Coordinates (`placement_transform: identity; object coordinates retained in campus world space`).
  - Baseline world bounds: `X = [875.274, 912.591]` (`37.32 m`), `Y = [-218.980, -178.712]` (`40.27 m`), `Z = [0.000, 10.720]` (`10.72 m`).
  - Exact 13-vertex GIS FID 829 footprint area: `643.10 m²`.
  - Local orthogonal architectural frame: origin `v07 = (875.563965, -209.968536)`, heading `θ = -22.0016°` (`+u` along SW edge `v07→v06` toward ESE; `+v` perpendicular toward NNE along the main building spine).

---

## 1. Critical Architectural Discovery (First-Pass Orientation Correction)

By overlaying all 13 GIS FID 829 ground vertices directly onto Esri World Imagery (`ortho_esri_z19.png` / `ortho_gis_overlay.png`) and cross-referencing six current high-resolution exterior photographs from the official chapter site (`https://purdueskulls.com`), we resolved the true 4-block architectural building-envelope and facade orientation (correcting a 90° orientation error in the first-pass building-envelope):

| Architectural Block | GIS Footprint Region (local `u, v`) | Real-World building-envelope & Heights | Photographic & Ortho Verification |
|---|---|---|---|
| **Block A — North 1-Story Sun Porch / Rooftop Terrace** | `v00–v01–v02` (`u ∈ [10.6, 18.8]`, `v ∈ [33.7, 38.3]`, `8.3 m × 4.6 m`) | 1-story white-painted brick & glazed conservatory (`Z = 0.0–3.75 m`) topped by a white cornice, flat roof deck (`3.75 m`), and **white Chippendale X-braced balustrade** (`Z = 4.82 m`). | Clearly visible on the **left** of the main parking-lot facade (`A7400306.jpg`, `A7400310.jpg`), on the **right** of the east lawn facade (`A7401168.jpg`), and as the projecting north flat terrace in `ortho_gis_overlay.png`. |
| **Block B — Main 3-Story Georgian Revival Chapter House** | `u ∈ [9.8, 26.2]`, `v ∈ [10.8, 33.8]` (`16.4 m × 22.9 m`, incl. recessed 2-story East colonnade `u ∈ [23.6, 26.1]`) | 3-story **white-painted Georgian brick** (`Z = 0.0–9.95 m`), white dentil cornice, and white-painted brick roof parapet punctuated by **6 recessed turned-baluster panels** reaching `Z = 10.72 m`, plus a central-north brick chimney stack. | `A7400306.jpg`, `A7400310.jpg`, `A7407221.jpg` (WNW parking-lot main facade); `A7401168.jpg`, `A7407756.jpg`, `A7405023.jpg` (ESE lawn colonnade facade). |
| **Block C — Recessed 2-Story Connector Link** | `v11–v12` junction (`u ∈ [5.85, 9.81]`, `v ∈ [8.65, 11.18]`, `~4.0 m × 2.5 m`) | 2-story recessed white-painted brick hyphen (`Z = 0.0–6.95 m`) linking the Main House to the South Annex Wing, with 1F & 2F windows, fascia, and downspout. | Explicitly photographed between the main 3-story facade and the SKULLS mural wall in `A7400306.jpg` and `A7407221.jpg`. |
| **Block D — South Perpendicular 3-Story Residential Annex Wing** | `v05–v06–v07–v08–v09–v10` (`u ∈ [0.0, 23.1]`, `v ∈ [0.0, 10.9]`, `23.1 m × 10.9 m`) | 3-story white-painted brick flat-roofed wing (`Z = 0.0–9.50 m`, coped parapet to `10.10 m`) with west corner brick chimney stack and the iconic **Phi Kappa Sigma / SKULLS Coat of Arms mural** on its WNW/North parking-lot facing wall (`v08–v10`). | `A7400306.jpg`, `A7407221.jpg` (right side showing the mural wall, corner chimney, and west-end dark-sash windows); `ortho_gis_overlay.png` (perpendicular south rectangular wing). |

---

## 2. Photographically Verified Exterior Details

1. **WNW Parking-Lot Entrance Facade (`Edge 12→0`, `v ∈ [11.2, 33.8]`)**:
   - **7-bay symmetric Georgian composition** (3 flanking bays left + central 2-story projecting brick pavilion + 3 flanking bays right).
   - **Central Projecting Pavilion**:
     - **1F Portal**: Classical white surround with 4 Tuscan pilasters/engaged columns framing two vertical sidelights and a dark charcoal-black wood front door displaying diagonal brass **`2 3 4`** house numbers, shallow arched molded transom panel, entablature frieze with dark-bronze 3D raised **`ΦΚΣ`** Greek letters, dentil cornice, and twin flanking brass carriage lanterns.
     - **2F**: Centered triple-window composition (narrow flanking sashes + wider central window) beneath a crisp **classical white triangular pediment** with raking cornice.
     - **3F**: Single centered shuttered window directly above the pediment, flanked by 3 shuttered windows on each side.
   - **Fenestration & Trim**: 6-over-6 white double-hung sashes in recessed brick openings, white-painted sills, flanking **near-black louvered shutters**, subtle belt course beneath 3F, bold projecting roof cornice, and **6 recessed white balustrade panels** integrated into the white brick parapet.
2. **ESE Grand Lawn Colonnade Facade (`Edge 3→4`, `v ∈ [10.8, 33.8]`)**:
   - **2-Story Monumental White Colonnaded Veranda/Portico** inset cleanly within the GIS east boundary (`u ∈ [23.6, 26.1]`): 4 tall 2-story square white piers supporting a full-width entablature and **second-floor rooftop terrace enclosed by white Chippendale X-braced wooden railing** (`A7401168.jpg`, `A7407756.jpg`).
   - **Centered Projecting Brick Entry Bay**: Classical triangular white pediment over **double white glass-paned French doors** (`A7405023.jpg`), wide concrete porch deck inlaid with black **`ΦΚΣ`** letters, broad concrete steps descending toward the east lawn (`A7407756.jpg`), and a 2F shuttered sash window directly above the pediment.
3. **South Wing Parking-Lot Mural Wall (`v08–v10`) & South/West Elevations (`v06–v07`, `v07–v08`, `v05–v06`)**:
   - Crisp black-bordered painted brick mural on the north-facing parking-lot wall (`"Phi Kappa Sigma"` gothic banner, `"SKULLS"`, Black & Old Gold Coat of Arms shield, `"STELLIS AEQUUS DURANDO"` banner — verified in `A7407221.jpg`).
   - White brick corner chimney stack at `v08`, dark-framed sash windows on the west end (`v07–v08`), and regular 3-story shuttered Georgian windows along the south lawn elevation (`v06–v07`) and east wing end (`v05–v06`), plus a south courtyard/patio double door.
4. **Material Palette (Calibrated for Neutral Daylight `bg=0.16, AgX exp=0.0`)**:
   - Exterior White-Painted Brick (warm limestone-ivory painted masonry with mortar relief & subtle weathering, albedo calibrated so brick relief reads cleanly without clipping).
   - Crisp Classical White Trim (pilasters, pediments, cornices, balustrade panels, Chippendale railings, window casings).
   - Near-Black Louvered Shutters & Dark Charcoal Entry Door.
   - Light-Gray Weathered EPDM Flat Roofs with galvanized metal parapet counterflashing, rooftop RTUs, roof access hatch, plumbing vents, and grounded white downspouts.
   - Phi Kappa Sigma Heraldic Colors: **Black & Old Gold** (matching official chapter regalia seen in `A7405023.jpg` and `A7405135.jpg`).

---

## 3. Chapter House Interior Program (3 Full Furnished Floors)

Since no public architectural floor plans of 234 Littleton St are published (official chapter media documents the basement/downstairs event room "The Pit" with black-and-white Skull & Ouroboros emblem in `A7405135.jpg` and `A7407239.jpg`, plus common living/dining/study and upper residential floors housing ~45–60 brothers), our 3-story interior follows authentic 1927 Purdue Collegiate Georgian Revival fraternity architecture aligned cleanly with every exterior window and door:

- **Floor 1 (`Z = 0.28 m` to `3.38 m`, `3.10 m` clear ceiling — Grand Social, Dining & Commons Level)**:
  - **Grand Entry Foyer & Main Staircase** (centered behind the WNW `234` portal): Black-and-white checkered marble floor, white wainscoting, coat bench, Phi Kappa Sigma heritage crest plaque, framed composite gallery, and wide oak-and-white-spindle staircase ascending 1F→2F with continuous sloped stringers and full guardrails.
  - **Great Room / Formal Living Parlor** (Main House East & Center overlooking the East Lawn Colonnade, opening through the French doors): Rich oak hardwood floors, brick/limestone fireplace with black-and-gold chapter crest overmantel, leather & charcoal sofas on legs, oak coffee tables, Persian-patterned area rugs, trophy display cases, and framed chapter composites.
  - **North Sun Porch / Conservatory Lounge** (Block A, `v ∈ [33.7, 38.3]`): Sunlit glazed conservatory with tiled floor, wicker/wood club chairs, game/card tables, and potted greenery visible through all north/west/east sunroom windows.
  - **Formal Dining Hall** (South Wing West & Center, `v ∈ [0.34, 10.55]`): Long walnut/oak banquet dining tables with 4-legged black-and-gold upholstered chairs, sideboard buffet credenza, wall sconces, and warm chandeliers.
  - **Commercial Chapter Kitchen** (Main House South / Connector & South Wing East, strictly along solid walls — zero blocked windows!): Commercial gray quarry tile floor, 6-burner stainless range with cast-iron grates & ducted exhaust hood on solid partition wall, stainless central prep island, 3-compartment stainless sink with arched chrome gooseneck faucet, twin double-door stainless reach-in coolers, and bright linear ceiling troffers.
  - **Chapter Library / Study Room** (Main House NW behind left front bays): Open-front hollow walnut bookcases stocked with colorful books, long walnut study table, ergonomic caster chairs, and warm library lamps.
  - **Rear Enclosed Service Stairwell & 1F Powder Room / Mudroom**: Connects 1F→2F→3F cleanly inside South-East core.
- **Floor 2 (`Z = 3.68 m` to `6.68 m`, `3.00 m` clear ceiling — Chapter Hall, Residential Suites & Communal Bath)**:
  - **2F Upper Stair Gallery & East Terrace Hall** (opening onto the 2F Colonnade Rooftop Terrace and North Sun Porch Terrace): Guarded 3-sided balustrade around 1F→2F stairwell, framed chapter composites, and 2F→3F upper staircase.
  - **Formal Chapter Meeting & Recreation Room** (Main House North-East / North): Long walnut executive chapter table, black-and-gold officers' chairs, wall-mounted crest & presentation board, billiards/rec lounge seating.
  - **Double-Loaded Residential Corridors** (Main House & South Wing) with framed paneled wood doors and bronze lever handles on BOTH sides.
  - **Brothers' Bedrooms (Rooms 201–208)** positioned cleanly along every exterior windowed perimeter so every 2F window looks into a warmly lit furnished bedroom (beds with headboards/linens/pillows, study desks with ergonomic caster chairs & stand monitors, seamed wardrobes with pulls, area rugs, framed posters/art).
  - **2F Tiled Communal Bathroom** (subway-tile wainscot, mosaic tile floor, marble multi-sink vanity clear of door swing with recessed porcelain basins, arched chrome faucets & mirrors, floor-anchored toilet stalls with hinged doors/latches, joined 2-piece porcelain toilets with grab bars, tiled shower stalls with curtains & chrome fixtures) + **2F Laundry Room**.
- **Floor 3 (`Z = 6.98 m` to `9.65 m` main / `9.22 m` south wing — Upper Residential Floor)**:
  - **3F Stair Landing** (fully guarded 3-sided balustrade) & double-loaded residential corridors with paneled doors & dual-side lever handles.
  - **Brothers' Bedrooms (Rooms 301–310)** lining ALL windowed exterior walls on both Main House and South Wing (beds, desks with monitors & caster chairs, wardrobes, area rugs, ceiling drum fixtures).
  - **3F Study Lounge & Archives** + **3F Tiled Communal Bathroom** (full vanity, stalls, toilets, showers).

---

## 4. Primary Sources Referenced
1. Purdue ArcGIS Campus Building Footprints (`FID 829`, `BUILDING_N = "Phi Kappa Sigma"`, 13 vertices, `643.10 m²`), extracted directly from verified baseline asset `audit/phi_kappa_sigma_fid829/second_pass/baseline/baseline.blend`.
2. Official Alpha Xi Chapter Website (`https://purdueskulls.com`): 10 public chapter photographs archived in `audit/phi_kappa_sigma_fid829/second_pass/sources/` (`A7400306.jpg`, `A7400310.jpg`, `A7407221.jpg`, `A7401168.jpg`, `A7407756.jpg`, `A7405023.jpg`, `A7405135.jpg`, `A7407239.jpg`, `A7402323.jpg`, `A7405666.jpg`).
3. Esri World Imagery Zoom-19 Aerial Orthophoto (`ortho_esri_z19.png` & GIS polygon registration `ortho_gis_overlay.png`) centered at `40.425602° N, 86.903159° W` (234 Littleton St, West Lafayette, IN).
