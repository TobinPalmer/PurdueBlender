# Rank 101: McDonald's — 605 W. Stadium Avenue (`massing_mcdonald_s_ab77b70`)

## 1. Identity, Footprint & Measured LiDAR Contract
- **Asset ID:** `massing_mcdonald_s_ab77b70`
- **Address:** 605 W. Stadium Avenue, West Lafayette, IN 47906 (intersection of W. Stadium Ave & Northwestern Ave, Store #1570)
- **Scene / Collection / Root:** `Building_massing_mcdonald_s_ab77b70` / `Asset_massing_mcdonald_s_ab77b70` / `AssetRoot_massing_mcdonald_s_ab77b70` (campus world coordinates, identity transform, matching `modular/manifest.json`)
- **Verified Footprint:** Exact 16-vertex OpenStreetMap way `256640455` (`511.54 m²`), registered 1:1 over Indiana GIO 2022–2025 6-inch leaf-off orthophoto (`indiana_ortho_osm_overlay.jpg`) and Esri z20 aerial (`esri_z20_stitched.jpg`).
  - **Local Orthogonal Frame:** Origin at SW/South corner `v02 = (45.221014, 390.860800)`, rotated `THETA_U = +37.899494°` (`+U` = NE across width `0.00..20.38 m`, `+V` = NW along length `-2.79..26.36 m`).
  - All 16 perimeter edges align strictly orthogonally in `(U, V)` to within `~1–2 cm`.
- **Measured 2018 3DEP LiDAR NDHM Heights (`ndhm_heights_2018.json`, tile `in2018_30001885_12_ndhm.tif`):**
  - *Note:* The prior first-pass massing severely underestimated height at `4.70 m` AND placed the dining storefront on the wrong facade (`v01->v02` is actually the Drive-Thru wall!).
  - **Main White TPO Roof Deck:** **`3.75 m`** (interior dining/kitchen ceiling `3.45 m`, dropped counter/banquette soffits `2.95–3.15 m`)
  - **Main Perimeter Parapet + Corrugated Silver Metal Fascia:** **`5.55 m`** (1.80 m tall parapet screening rooftop RTUs, LiDAR `5.5–5.7 m`)
  - **NE Central Limestone Entry Tower (Golden Arches `M`):** **`5.95 m`** (LiDAR `5.8–6.0 m`)
  - **SE Storefront Bay + Floating Curved Yellow McDonald's Eyebrow Arch:** **`6.65 m`** (parapet `5.60 m` + floating curved yellow eyebrow `6.0–6.7 m` in LiDAR)
  - **NW Drive-Thru Mechanical/Freezer Screen Corral:** **`3.65 m`** (LiDAR `3.5–3.8 m`)
  - **Rooftop Mechanical Units (5 RTUs + kitchen exhaust fans):** **`5.45–5.65 m`** seated on the `3.75 m` white TPO roof deck with gray Y-shaped walkway pads.

## 2. Photo-Verified Exterior Architecture (All 4 Facades — 18 Sources)
1. **NE Main Parking Entry Facade (`U = 20.38, V = -0.10..17.98`; `sv_03`, `sv_05`):**
   - Deep dark espresso-brown split-face masonry (`#3a2e28`) crowned by a continuous light-gray horizontally corrugated metal parapet fascia (`Z = 4.65..5.55 m`).
   - Projecting central warm-buff/limestone split-face entry tower (`V = 7.4..10.4, Z = 0..5.95 m`) featuring an illuminated 3D **Golden Arches `M`**, a projecting bright **McDonald's Yellow rectangular canopy awning** (`Z = 3.15..3.52 m`), and centered dark-bronze glazed entry doors.
   - Three wide dark-bronze storefront dining window bays (`2` south of tower, `1` north of tower) shaded by cantilevered **silver metal awnings on diagonal tie-rods**, plus a dark service door at the north step-back (`V = 18.0`).
2. **SE Main Front / Eyebrow Facade (`V = -2.79..0.00, U = 0.00..20.38`; `real_ext_01_night_entry_eyebrow.jpg`, `sv_06`, `sv_08`):**
   - **SW/SE Corner Entry Bay (`U = 0.0..4.1, V = -2.08..0.0`):** Dark charcoal/espresso split-face masonry with a **silver cantilevered entry canopy on diagonal tie-rods** carrying crisp 3D white **`Welcome`** lettering above corner dark-bronze glazed vestibule doors.
   - **Projecting Central Buff Storefront Bay (`U = 4.10..10.02, V = -2.78`):** Light warm-gray/buff split-face CMU framed by projecting corner piers, broad 4-bay dark-bronze dining storefront window shaded by a **curved bright yellow window awning**, **3D Golden Arches `M`** mounted right beside the awning, and crowned overhead by the iconic **curved floating McDonald's Gold Eyebrow Arch** supported on white vertical steel struts above the silver corrugated fascia (`Z = 5.95..6.65 m`)!
   - **Recessed East Dining Bay (`U = 10.02..16.24, V = -1.62`):** Dark espresso brick with broad dining storefront glazing and silver tie-rod awning, stepping cleanly into the SE/NE corner (`U = 16.24..20.38, V = -0.10`).
3. **SW Drive-Thru Facade (`U = 0.00, V = 0.00..26.36`, facing Northwestern Ave; `sv_08`, `sv_09`, `sv_10`):**
   - **NW Buff Corner Tower (`V = 19.0..21.8`):** Light buff split-face stone tower with vertical illuminated **Golden Arches `M`** facing Northwestern Ave (`sv_10`).
   - **Center Striped Drive-Thru Bay (`V = 4.2..16.8`):** Warm sand-tan/buff split-face masonry accented by **3 horizontal dark-espresso brick stripes** running cleanly between the **TWO drive-thru windows** (Pay/Cashier Window 1 at `V = 14.5`, Food Pickup Window 2 at `V = 5.8`, each with dark sliding glass frames & small dark metal weather hoods) + dark espresso service wall (`V = 16.8..21.8`) and dark espresso glazed corner dining bay (`V = 0.0..4.2`).
4. **NW Drive-Thru Order Corral & Twin Canopies (`V = 17.98..26.36, U = 0.00..15.78`, facing W. Stadium Ave; `sv_01`, `sv_02`, `indiana_ortho_osm_overlay.jpg`):**
   - Stepped dark-espresso brick utility/walk-in freezer enclosure (`V = 17.98..24.40`) with silver corrugated parapet trim, roof access ladder, and stainless exterior conduit/piping.
   - **Dual-Lane Drive-Thru Order Zone (`U = 0.0..12.4, V = 24.4..26.35`):** **Two curved bright-yellow cantilevered drive-thru canopies** on tall white steel columns (`ORDER HERE`), **illuminated digital drive-thru menu boards** (self-contained packed RGBA menu graphics), glowing pre-browse menu totem, yellow safety bollards, low planted mulch curb island with organic evergreen shrubs, and white steel overhead clearance gantry (`9'-0"`).

## 3. Photo-Verified Complete Walkable Interior (`real_int_01` & `real_int_02`)
1. **L-Shaped Modern McDonald's Dining Room (SE, East & NE perimeter):**
   - 18×18 diagonal warm-beige ceramic floor tiles, 2×2 acoustic ceiling tile (ACT) grid with crisp white dropped soffits and recessed round warm-white LED downlights (`100%` native invisible Cycles `AREA` lights).
   - **Signature Curved Espresso Banquette & Wrap-Around High-Top Counter (`real_int_02`):** Semi-circular dark-espresso wood partition housing cushioned curved booths inside, wrapped on the outside by a continuous cream-white laminate counter with **sculpted gray pedestal barstools**, white boxed ceiling drops & angled flat-screen TV.
   - **Self-Serve Beverage & Condiment Station (`real_int_02`):** Glossy bright **McDonald's golden-yellow subway-tile backsplash**, **3 stainless Coca-Cola soda/ice dispensers**, cup/lid/straw organizers, stainless tray ledge, red trash/tray cabinets & yellow `WET FLOOR` cone.
   - **Dual Freestanding EOTF Self-Order Kiosks** with packed glowing touch-screen UI graphics, plus perimeter upholstered booths, wood-laminate tables & contoured crimson/oak café chairs along the SE & NE storefront glazing, and glazed SE & NE entry vestibules with glowing red `EXIT` signs.
2. **Front Service Counter & McCafé Bar (`real_int_01`):**
   - Crisp white solid-surface counter with frosted glass sneeze guard, blue Ronald McDonald House donation bar, hanging **`pick up here`** order-status digital monitor, acrylic McCafé pastry case, twin POS registers, McCafé espresso/McFlurry bar, and **4 glowing packed digital menu screens** along the dropped white soffit.
3. **Full Commercial McDonald's Kitchen & Dual Drive-Thru Workstations (West/SW side):**
   - Commercial non-slip quarry tile floor, twin stainless exhaust hoods ducted cleanly into ceiling, **4-vat commercial French Fry station** with fry baskets & warm heat lamps, **twin clamshell burger grills**, central stainless **Heated Landing Zone (HLZ) prep & assembly line** with bun toasters & KVS order monitors, **dual drive-thru window counters** with POS screens & ABS automated drink dispenser, commercial 3-compartment stainless dish sink, metro dry-storage racks & walk-in stainless cooler/freezer doors.
4. **Tiled Men's & Women's ADA Restrooms + Manager's Office (North/NE-Rear):**
   - Privacy entry corridor with packed blue/white `RESTROOMS` ADA signs; ceramic floor tile, subway-tile wainscot, solid-surface counters with real 3D recessed oval porcelain sink basins, chrome goosenecks, framed mirrors, hand dryers, hinged toilet stalls, urinals (Men's) & ADA grab bars; plus furnished Manager's Office / Crew Break Alcove.

## 4. Source Inventory
All 18 verified primary sources (11 encircling Street View photos, 3 real interior/exterior store photos, Indiana GIO 6-in orthophoto + OSM overlay, Esri z20 stitched aerial, and Indiana 2018 3DEP LiDAR NDHM height matrix) are indexed with SHA-256 hashes in `audit/massing_mcdonald_s_ab77b70/second_pass/sources/source_index.json`.
