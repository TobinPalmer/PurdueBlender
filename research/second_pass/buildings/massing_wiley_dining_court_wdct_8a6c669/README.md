# Rank 119: Wiley Dining Court (`WDCT`) — Second-Pass Research Dossier

## 1. Identity, Manifest Contract & Measured GIS/LiDAR Geometry
- **Asset ID:** `massing_wiley_dining_court_wdct_8a6c669`
- **Asset Path:** `modular/buildings/massing_wiley_dining_court_wdct_8a6c669.blend`
- **Baseline Backup SHA-256:** `0a12600fb6d4c297ced05a5fd0382007c984180763df3642f5aef62e5565d16a` (`audit/massing_wiley_dining_court_wdct_8a6c669/second_pass/baseline/massing_wiley_dining_court_wdct_8a6c669_baseline.blend`, excluded by `.gitignore`)
- **Official Building:** Wiley Dining Court (`WDCT`), 498 N. Martin Jischke Dr., West Lafayette, IN 47906 (dedicated Oct. 2, 2008; architect Scholer Corp.; structural engineer Fink Roberts & Petrie; 500 seats, 47,460 GSF).
- **Purdue GIS:** `FID 649` (`WDCT`), exact footprint `81.63 m` E–W × `46.62 m` N–S (`3,052.77 m²`), local tangent projection centered on manifest `placement_origin_xy_m = [-597.574, 124.804]` (`lat 40.428524°, lon -86.920746°`).
- **Strict Manifest Contract:**
  - `Scene`: `Building_massing_wiley_dining_court_wdct_8a6c669`
  - `Collection`: `Asset_massing_wiley_dining_court_wdct_8a6c669`
  - `Root`: `Wiley Dining Court (WDCT)` at `(0, 0, 0)`, identity rotation/scale, local coordinates in meters
  - Local footprint bounds: `X = [-40.47, +41.13]`, `Y = [-22.24, +24.39]`, `Z = [0.00, 10.85]` m.

## 2. Measured Indiana 2018 3DEP LiDAR NDHM Heights (`in2018_29951885_12_ndhm.tif`)
Extracted at `2 m` grid resolution across the entire `81.6 × 46.6 m` footprint (`sources/ndhm_heights_2018.json`):
- **Stepped Corner & Kitchen Flat Roof Decks:** `Z = 5.0–5.2 m` (brick/limestone parapets `Z = 5.6–5.8 m`; rooftop AHU curbs `Z = 6.2 m`).
- **4-Sided Pitched Charcoal-Shingle Pavilion Roof Ring:** outer eaves `Z = 5.7–5.8 m`, perimeter ring ridges `Z = 9.8–10.2 m`, projecting **West Entrance Gable** (`Y = 0`, ridge `Z = 10.0–10.1 m`) and **symmetric North & South Vaulted Dining Hall Gables** (`X = -10.0`, ridges `Z = 9.2–10.0 m`; decorative limestone gable crest finials `Z = 10.65–10.85 m`).
- **Central Recessed Clerestory Light Well (`X = -20.5..+0.5, Y = -9.0..+9.0`):** flat white-membrane mechanical deck `Z = 6.1–6.2 m`, carrying 2 rows of 5 stainless exhaust hoods rising to `Z = 7.1–7.4 m`, surrounded by tall interior clerestory windows (`Z = 7.2–9.4 m`).
- **SE Screened Loading/Dumpster Enclosure (`X = +37.3..+41.1, Y = -15.6..-10.1`):** brick screen wall `Z = 2.7–2.9 m`.
- **South-East Ground-Level Patio/Planter Zone (`X = +10..+37, Y = -22..-16`):** `Z = 0.1–0.4 m` paved terrace & low brick/limestone knee curb.

## 3. Critical Architectural Corrections Over First-Pass `8.0/10` Asset
1. **Corrected Roof & Orientation (Esri z20 + 3DEP LiDAR + April 2026 GSV):** Replaced the wrong first-pass single N–S gable shell with the true **4-sided charcoal-shingle hip/gable pavilion ring** (`West` bowed entrance gable + symmetric `North` & `South` vaulted 4-bay arched dining gables + `East` ring slope) framing the **central recessed white-membrane mechanical well** with upper clerestory windows and 10 exhaust hoods, plus the **East flat-roofed brick commercial kitchen wing**.
2. **Authentic West Entrance Facade (`sv_01`, `purdue_wiley_exterior_2008.jpg`):** Gently curved 5-bay bowed window wall separated by full-height Indiana limestone piers under a monumental curved smooth Indiana limestone entablature (`Z = 4.10..5.45 m`), brick gable pediment with carved 3-panel vertical limestone medallion & peaked finial, and twin flanking deeply recessed glazed double-door entrance vestibules.
3. **Symmetric North & South Vaulted Dining Gables (`frp_wiley_reference_01.jpg`, `sv_06`):** 4-bay sweeping segmental-arched window walls (`1 + 2 tall center + 1`) separated by wide red-brick piers with horizontal limestone bands, curved limestone architrave + central keystone, 3-slot vertical gable crest, stepped shoulder parapets, and flanking tall mullioned dining windows.
4. **East Loading Dock & Service Wing (`sv_07`, `sv_08`):** Recessed cantilevered loading dock canopy over raised concrete dock platform (`Z = 1.10 m`), twin overhead steel delivery doors, recessed service door, concrete dock ramp w/ steel rail, and SE brick-walled dumpster screen enclosure.

## 4. Complete Walkable Interior Program (`frp_wiley_reference_02..04.jpg`, 2008 Dedication)
- **West Entry Lobby & Check-In (`X = -40..-24.5, Y = -12.5..+12.5`):** Dark-charcoal & cream speckled terrazzo, curved walnut host/BoilerExpress card-swipe counter w/ POS stations, bowed West window seating, flanked by **NW & SW Multi-Fixture Tiled ADA Restrooms** (subway wainscot, Shaker walnut double vanities w/ true 3D hollow recessed porcelain basins, glossy mirrors, grounded slate stalls).
- **North & South Grand Vaulted Dining Halls (`X = -24..+6.5, Y = ±9.5..±23.8`):** Soaring tongue-and-groove vaulted oak plank ceilings, suspended twin-rail frosted-cylinder chandeliers (`frp_wiley_reference_02..04`), warm patterned rust-brown carpet, communal 10-seat & round 6-seat oak/slate pedestal tables, ladder-back walnut chairs, **South booth seating w/ large-screen Purdue TVs**, and colorful abstract geometric wall art in the East dining alcoves.
- **Central "Marketplace" Culinary Serving Ring (`X = -21..+1.5, Y = -9..+9`):** Clerestory-lit terrazzo promenade beneath sculpted curved burgundy-and-cream dropped soffit canopies, featuring 6 authentic branded stations w/ curved walnut fronts, glass sneeze guards, steam tables, vent hoods & packed signage: **`LA FONDA`**, **`MOZZARELLA FRESCA`**, **`CHURRASCARIA`**, **`CLASSICS`**, **`DELECTABLES`** (w/ diner-style stool counter & pastry case), **`CAFFÉ ORIGINS`** (espresso/beverage bar & 3-tier woven fruit baskets), plus central Fresh Salad & Gluten-Friendly island.
- **East Commercial Kitchen, Dish Return, Walk-In Coolers & Receiving Bay (`X = +9.5..+36.8`):** Student tray-return conveyor window, commercial dishmachine room, main stainless cooking/prep line w/ ranges/combi-ovens/hoods, stocked walk-in cooler & freezer, dry-storage pallet racks facing the twin loading dock doors, and enclosed Chef/Manager's office.

## 5. Primary Sources (`audit/massing_wiley_dining_court_wdct_8a6c669/second_pass/sources/`)
20 verified primary sources indexed with SHA-256 hashes in `sources/source_index.json` (Esri z20 aerial + FID 649 overlay, 2018 3DEP LiDAR NDHM matrix, Purdue GIS JSON, 2008 official Purdue photo, 4 Scholer/FRP interior & exterior photos, and 9 encircling rectilinear Google Street View crops `sv_01..sv_09` including April 2026 leaf-off imagery).
